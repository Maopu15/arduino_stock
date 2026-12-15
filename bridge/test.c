#include <stdint.h>
#include <stdbool.h>
#include <stdalign.h>
#include <string.h>
#include <assert.h>
enum { USB_KEY_EP=6 };
static uint64_t now;
static int reports;
static uint64_t get_system_time(void) {return now;}
static void usb_send(int ep,uint8_t *data,int size) {
  uint8_t expected[8]={0};
  if (!(reports%2)) { expected[0]=5; expected[2]=0x42; }
  assert(ep==6 && size==8 && !memcmp(data,expected,8));
  ++reports;
}
#include "stock.h"
static void feed(const char *s) {while(*s) keyboard_byte(*s++);}
int main(void) {
  const char *event="STOCK_BUTTON\r\n";
  keyboard_reset(false);
  feed(event);
  keyboard_reset(true);
  feed("garbageSTOCK_BUTTON\r\nSTOCK_BUTTON\nSTOCK_");
  now=150;
  feed("BUTTON\r\n");
  assert(reports==0);
  feed(event);
  assert(reports==1);
  keyboard_done(0);
  now+=39;
  keyboard_task();
  assert(reports==1);
  now++;
  keyboard_task();
  assert(reports==2);
  keyboard_done(0);
  now+=3000;
  keyboard_task();
  assert(reports==2);
  feed(event);
  keyboard_done(0);
  now+=50;
  keyboard_task();
  assert(reports==4);
}
