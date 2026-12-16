#include "em_chip.h"
#include "em_cmu.h"
#include "em_gpio.h"
#include "em_emu.h"
#include "em_usb.h"
#include "button.h"

#ifdef LAYOUT_hu
#define HUNGARIAN true
#else
#define HUNGARIAN false
#endif
#define EP 0x81
#define ALIGNED __attribute__((aligned(4)))

// Local prototype VID/PID. Obtain an assigned pair before distribution.
static const USB_DeviceDescriptor_TypeDef device ALIGNED = {
    .bLength = 18, .bDescriptorType = 1, .bcdUSB = 0x0200,
    .bMaxPacketSize0 = 64, .idVendor = 0xcafe, .idProduct = 0x4712,
    .bcdDevice = 0x0101, .iProduct = 1, .bNumConfigurations = 1
};
static const uint8_t report_descriptor[] ALIGNED = {
    0x05,1, 0x09,6, 0xa1,1, 0x05,7, 0x19,0xe0, 0x29,0xe7,
    0x15,0, 0x25,1, 0x75,1, 0x95,8, 0x81,2, // modifiers
    0x95,1, 0x75,8, 0x81,1, // reserved
    0x95,6, 0x75,8, 0x15,0, 0x25,101, 0x19,0, 0x29,101, 0x81,0, 0xc0
};
static const uint8_t config[] ALIGNED = {
    9,2,34,0,1,1,0,0x80,50,
    9,4,0,0,1,3,0,0,0,
    9,0x21,0x11,1,0,1,0x22,sizeof(report_descriptor),0,
    7,5,EP,3,USB_FS_INTR_EP_MAXSIZE,0,8 // 64-byte endpoint, 8-byte reports, 8 ms polls
};
STATIC_CONST_STRING_DESC_LANGID(lang, 4, 9);
STATIC_CONST_STRING_DESC(product,'G','G','1','2',' ','S','t','o','c','k',' ','B','u','t','t','o','n');
static const void *const strings[] = {&lang, &product};
static const uint8_t buffers[] = {1,1};
static Button button;
static uint8_t packet[8] ALIGNED, control[8] ALIGNED;
static uint8_t idle_rate;
static unsigned elapsed;
static bool release_needed;

static bool locked;
static int completed(USB_Status_TypeDef status, uint32_t sent, uint32_t left);

static bool send_key(uint8_t mod, uint8_t key)
{
    if (USBD_EpIsBusy(EP)) return false;
    packet[0] = mod;
    packet[2] = key;
    elapsed = 0;
    return USBD_Write(EP, packet, 8, completed) == USB_STATUS_OK;
}

static int completed(USB_Status_TypeDef status, uint32_t sent, uint32_t left)
{
    if (!locked && USBD_GetUsbState() == USBD_STATE_CONFIGURED)
        finish(&button, status == USB_STATUS_OK && sent == 8 && left == 0);
    return USB_STATUS_OK;
}

// SysTick and USB have equal IRQ priority. Neither can preempt the other.
void SysTick_Handler(void)
{
    if (locked || USBD_GetUsbState() != USBD_STATE_CONFIGURED) return;
    if (release_needed) {
        release_needed = false;
        submit(&button, send_key, 0, 0);
    }
    unsigned pins = GPIO_PortInGet(gpioPortD);
    unsigned buttons = ((pins & (1u<<5)) ? 0 : 1) | ((pins & (1u<<8)) ? 0 : 2);
    tick(&button, buttons, HUNGARIAN, send_key);
    if (idle_rate && ++elapsed >= 4u*idle_rate && button.phase == IDLE && !button.next)
        submit(&button, send_key, 0, 0);
    if (button.phase == FAILED) {
        locked = true;
        // LED0 is active low. Latch the fault until power is removed.
        switch (button.fault) {
        case PRESS_TIMEOUT:   GPIO_PinOutClear(gpioPortA, 12); break; // red
        case RELEASE_TIMEOUT: GPIO_PortOutClear(gpioPortA, (1u<<12) | (1u<<14)); break; // purple
        case REJECTED:        GPIO_PinOutClear(gpioPortA, 14); break; // blue
        default:              GPIO_PortOutClear(gpioPortA, (1u<<12) | (1u<<13)); break; // yellow
        }
        USBD_Disconnect();
    }
}

static void state_change(USBD_State_TypeDef old, USBD_State_TypeDef next)
{
    (void)old;
    button = (Button){0};
    memset(packet, 0, sizeof packet);
    release_needed = true;
    if (next == USBD_STATE_DEFAULT) idle_rate = 0;
}

static int setup(const USB_Setup_TypeDef *s)
{
    if (s->wIndex != 0) return USB_STATUS_REQ_UNHANDLED;
    unsigned len = s->wLength;
    switch ((s->bmRequestType << 8) | s->bRequest) {
    case 0x8106: // GET_DESCRIPTOR, interface zero
        if (s->wValue == 0x2200)
            return USBD_Write(0, (void *)report_descriptor,
                len < sizeof(report_descriptor) ? len : sizeof(report_descriptor), NULL);
        if (s->wValue == 0x2100) {
            static uint8_t hid[12] ALIGNED;
            memcpy(hid, config + 18, 9);
            return USBD_Write(0, hid, len < 9 ? len : 9, NULL);
        }
        break;
    case 0x210a: // SET_IDLE
        idle_rate = s->wValue >> 8;
        elapsed = 0;
        return USB_STATUS_OK;
    case 0xa102: // GET_IDLE
        control[0] = idle_rate;
        return USBD_Write(0, control, len ? 1 : 0, NULL);
    case 0xa101: // GET_REPORT
        if (s->wValue != 0x0100) return USB_STATUS_REQ_ERR;
        memcpy(control, packet, 8);
        return USBD_Write(0, control, len < 8 ? len : 8, NULL);
    }
    return USB_STATUS_REQ_UNHANDLED;
}

static const USBD_Callbacks_TypeDef callbacks = {
    .setupCmd = setup, .usbStateChange = state_change
};
static const USBD_Init_TypeDef init = {
    .deviceDescriptor = &device, .configDescriptor = config,
    .stringDescriptors = strings, .numberOfStrings = 2,
    .bufferingMultiplier = buffers, .callbacks = &callbacks
};

int main(void)
{
    CHIP_Init();
    // SLTB009A keyboard example and BRD2207A board settings. USB itself
    // stays on the recovered 48 MHz USHFRCO, separate from the CPU.
    EMU->R5VOUTLEVEL = 10U << _EMU_R5VOUTLEVEL_OUTLEVEL_SHIFT;
    EMU_DCDCInit_TypeDef dcdc = EMU_DCDCINIT_DEFAULT;
    EMU_DCDCInit(&dcdc);
    CMU_HFXOInit_TypeDef hfxo = CMU_HFXOINIT_DEFAULT;
    hfxo.ctuneSteadyState = 132;
    CMU_HFXOInit(&hfxo);
    CMU_ClockSelectSet(cmuClock_HF, cmuSelect_HFXO);
    CMU_ClockEnable(cmuClock_GPIO, true);
    GPIO_PinModeSet(gpioPortD, 5, gpioModeInputPull, 1);
    GPIO_PinModeSet(gpioPortD, 8, gpioModeInputPull, 1);
    GPIO_PinModeSet(gpioPortA, 12, gpioModePushPull, 1);
    GPIO_PinModeSet(gpioPortA, 13, gpioModePushPull, 1);
    GPIO_PinModeSet(gpioPortA, 14, gpioModePushPull, 1);
    if (USBD_Init(&init) != USB_STATUS_OK) {
        GPIO_PortOutClear(gpioPortA, 7u << 12); // white
        for (;;) {}
    }
    SysTick_Config(SystemCoreClockGet() / 1000);
    NVIC_SetPriority(SysTick_IRQn, NVIC_GetPriority(USB_IRQn));
    for (;;) {} // Stay in EM0 as in the tested diagnostic.
}
