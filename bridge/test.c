#include <stdint.h>
#include <stdbool.h>
#include <stdalign.h>
#include <string.h>
#include <assert.h>
enum { USB_KEY_EP=6 };
static uint64_t now;
static int reports;
static const char expected[]="https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla";
static uint64_t get_system_time(void) {return now;}
static void usb_send(int ep,uint8_t *data,int size) {
  assert(ep==6 && size==8);
  unsigned i=(reports/2)%(sizeof(expected)+1);
  uint8_t m=data[0], k=data[2];
  assert(!data[1] && !memcmp(data+3,(uint8_t[5]){0},5));
  if (reports%2) assert(!m && !k);
  else if(i==0) assert(m==8 && k==0x15);
  else if(i==sizeof(expected)) assert(!m && k==0x28);
  else {
    assert(m==0 || m==2);
    char c=0;
    if(k>=4 && k<=29) {
      c=(m?'A':'a')+k-4;
      if(HUNGARIAN_LAYOUT && c=='z') c='y';
    } else if(k==0x37 && !m) c='.';
    else if(k==(HUNGARIAN_LAYOUT?0x37:0x33) && m) c=':';
    else if(k==(HUNGARIAN_LAYOUT?0x23:0x38) && m==(HUNGARIAN_LAYOUT?2:0)) c='/';
    assert(c==expected[i-1]);
  }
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
  for(int n=1;n<=2;n++) {
    feed(event);
    for(int ms=0;ms<4000;ms++,now++){
      if (ms==400) feed(event);
      if (busy) keyboard_done(0);
      keyboard_task();
      if(ms==800) assert(reports==(n-1)*2*(sizeof(expected)+1)+2);
    }
    assert(!running && !held && reports==n*2*(sizeof(expected)+1));
  }
}
