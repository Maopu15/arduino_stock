SDK ?= sdk
P = $(SDK)/platform
D = $(P)/Device/SiliconLabs/EFM32GG12B
U = $(P)/middleware/usb_gecko
CC = arm-none-eabi-gcc
CFLAGS = -mcpu=cortex-m4 -mthumb -mfloat-abi=soft -std=gnu11 -Os -g -Wall \
 -ffunction-sections -fdata-sections -D__STACK_SIZE=4096 -DEFM32GG12B810F1024GM64 \
 -I. -I$(D)/Include -I$(P)/CMSIS/Core/Include -I$(P)/common/inc -I$(P)/emlib/inc -I$(U)/inc
SRC = $(D)/Source/GCC/startup_efm32gg12b.S $(D)/Source/system_efm32gg12b.c \
 $(addprefix $(P)/emlib/src/em_,cmu.c core.c emu.c gpio.c msc.c system.c timer.c) \
 $(addprefix $(U)/src/em_usb,d.c dch9.c dep.c dint.c hal.c timer.c)
LDFLAGS = -T$(D)/Source/GCC/efm32gg12b.ld -Wl,--gc-sections --specs=nosys.specs --specs=nano.specs
all: build/mnb-nas100-us.hex build/mnb-nas100-hu.hex
build/mnb-nas100-%.hex: main.c button.h usbconfig.h Makefile $(SRC)
	mkdir -p build
	$(CC) $(CFLAGS) -DLAYOUT_$* main.c $(SRC) $(LDFLAGS) -o build/mnb-nas100-$*.elf
	arm-none-eabi-size build/mnb-nas100-$*.elf
	arm-none-eabi-objcopy -O ihex build/mnb-nas100-$*.elf $@
test:
	mkdir -p build
	cc -std=c11 -Wall -Wextra -Werror test.c -o build/test
	build/test
	python3 gg12_test.py --self-test
.PHONY: all test
