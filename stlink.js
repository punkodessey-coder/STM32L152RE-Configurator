(function(){
let selectedFirmware=null, lastBuild=null, busy=false;
const $=id=>document.getElementById(id);
function appendTerminal(kind,message){
 const box=$('terminal'); if(!box)return;
 const stamp=new Date().toLocaleTimeString();
 const prefix=kind==='error'?'[ОШИБКА]':kind==='success'?'[ГОТОВО]':kind==='stage'?'[ЭТАП]':kind==='command'?'[CMD]':kind==='start'?'[СТАРТ]':'[LOG]';
 box.textContent += '\n'+stamp+' '+prefix+' '+message;
 box.scrollTop=box.scrollHeight;
 $('terminal-state').textContent=kind==='error'?'Ошибка':kind==='success'?'Завершено':kind==='start'?'Выполняется':'Работа';
}
window.appendTerminal=appendTerminal;
function setBusy(value){busy=value;$('build-firmware').disabled=value;$('flash-firmware').disabled=value||!selectedFirmware;}
async function build(){
 if(busy)return; if(!window.pywebview?.api){appendTerminal('error','Сборка доступна только в установленном Windows-приложении.');return;}
 setBusy(true);$('build-status').textContent='Выполняется сборка…';$('build-status').className='status warn';
 appendTerminal('start','Сборка прошивки для STM32L152RET6');
 try{
  const result=await window.pywebview.api.build_firmware(JSON.stringify({...cfg,part:'STM32L152RET6'}));
  if(!result.ok)throw new Error(result.message||'Сборка завершилась ошибкой.');
  lastBuild=result;selectedFirmware=result.hex;$('firmware-path').textContent='Готовый HEX: '+result.hex;$('firmware-path').className='status good';
  $('build-status').textContent='Сборка завершена. Созданы ELF, HEX и BIN.';$('build-status').className='status good';$('flash-firmware').disabled=false;
 }catch(e){$('build-status').textContent=e.message;$('build-status').className='status bad';appendTerminal('error',e.message);}
 finally{setBusy(false);}
}
async function choose(){
 if(!window.pywebview?.api){appendTerminal('error','Диалог выбора файла доступен в Windows-приложении.');return;}
 const path=await window.pywebview.api.choose_firmware();if(path){selectedFirmware=path;$('firmware-path').textContent=path;$('firmware-path').className='status good';$('flash-firmware').disabled=busy;}
}
async function check(){
 if(!window.pywebview?.api){$('flash-status').textContent='Доступно в настольной версии.';return;}
 $('flash-status').textContent='Проверка ST-LINK…';
 try{const r=await window.pywebview.api.status();$('flash-status').textContent=r.connected?'ST-LINK обнаружен.':r.message;$('flash-status').className='status '+(r.connected?'good':'bad');appendTerminal('info',r.message);}
 catch(e){$('flash-status').textContent=e.message;$('flash-status').className='status bad';}
}
async function flash(){
 if(busy||!selectedFirmware||!window.pywebview?.api)return;
 if(!confirm('Записать выбранную прошивку во Flash STM32L152RET6, проверить запись и выполнить Reset?'))return;
 setBusy(true);$('flash-status').textContent='Идёт запись…';$('flash-status').className='status warn';
 try{const r=await window.pywebview.api.flash(selectedFirmware);if(!r.ok)throw new Error(r.message||'Ошибка загрузки.');$('flash-status').textContent='Прошивка записана, проверена и МК перезапущен.';$('flash-status').className='status good';}
 catch(e){$('flash-status').textContent=e.message;$('flash-status').className='status bad';appendTerminal('error',e.message);}
 finally{setBusy(false);}
}
document.addEventListener('DOMContentLoaded',()=>{
 $('build-firmware').onclick=build;$('choose-firmware').onclick=choose;$('flash-firmware').onclick=flash;$('check-stlink').onclick=check;
 $('clear-terminal').onclick=()=>{$('terminal').textContent='Терминал очищен.';$('terminal-state').textContent='Ожидание';};
});
window.addEventListener('pywebviewready',()=>appendTerminal('info','Настольный API готов. Для сборки нажмите «Собрать прошивку».'));
})();