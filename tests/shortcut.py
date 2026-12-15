"""Simulate the sketch loop and BLE signal handler with a fake clock and radio."""
from pathlib import Path
import tempfile
import subprocess

source = (Path(__file__).resolve().parents[1] / 'StockShortcut/StockShortcut.ino').read_text()
loop = source[:source.index('void sl_bt_on_event')]
signal = source[source.index('case sl_bt_evt_system_external_signal_id:'):source.index('// Default event handler')]
test = r"""
#include <cassert>
#include <cstdint>
#include <cstring>
enum { LOW=0, BTN_BUILTIN, INPUT_PULLUP, LED_BUILTIN, OUTPUT, LED_BUILTIN_INACTIVE };
constexpr int SL_STATUS_OK=0, sl_bt_evt_system_external_signal_id=1;
bool down=true;
unsigned long ticks=0;
int count=0;
void pinMode(int,int){}
void digitalWrite(int,int){}
int digitalRead(int){return !down;}
unsigned long millis(){return ticks;}
void delay(int ms){ticks+=ms;}
void sl_bt_external_signal(int);
int sl_bt_gatt_server_notify_all(int,int size,uint8_t* bytes){
  uint8_t expected[8]={};
  if(count%2==0){expected[0]=5; expected[2]=0x42;}
  assert(size==8 && !memcmp(bytes,expected,8));
  ++count;
  return SL_STATUS_OK;
}
""" + loop + r"""
void sl_bt_external_signal(int value){
  struct {struct {struct {int extsignals;} evt_system_external_signal;} data;} event;
  auto evt=&event;
  evt->data.evt_system_external_signal.extsignals=value;
  int sc;
  switch(1){
""" + signal + r"""
  }
}
void run(bool state,int ms){down=state; for(int i=0;i<ms;i+=2)loop();}
int main(){
  setup();
  run(true,100);run(false,100);run(true,100);run(false,100);
  assert(count==0);
  notification_enabled=true;
  run(true,8);run(false,6);run(true,40);
  assert(count==1);
  run(true,3000);
  assert(count==2);
  run(false,50);run(true,100);
  assert(count==4);
}
"""
with tempfile.TemporaryDirectory() as folder:
    binary = Path(folder) / 'test'
    subprocess.run(['g++','-std=c++11','-x','c++','-','-o',binary],input=test,text=True,check=True)
    subprocess.run([binary],check=True)
print('Shortcut simulation passed')
