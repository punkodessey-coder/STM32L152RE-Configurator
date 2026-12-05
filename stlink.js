(function(){
let firmwarePath=null, connected=false;
const el=id=>document.getElementById(id);
function show(id,msg,kind){const n=el(id);if(!n)return;n.textContent=msg;n.className='status '+(kind||'');}
function log(msg){el('stlink-log').textContent=msg||'Нет вывода от STM32CubeProgrammer.';}
function updateButton(){el('stlink-flash').disabled=!(firmwarePath&&connected&&window.pywebview&&window.pywebview.api);}
async function check(){show('stlink-status','Проверка STM32CubeProgrammer / ST-LINK…','warn');try{if(!window.pywebview||!window.pywebview.api)throw new Error('Функции ST-LINK доступны только в настольной версии приложения.');const r=await window.pywebview.api.status();connected=!!r.connected;show('stlink-status',r.connected?'ST-LINK обнаружен. Можно прошивать.':r.message,r.connected?'good':'bad');log(r.message);updateButton();}catch(e){connected=false;show('stlink-status',e.message,'bad');updateButton();}}
async function choose(){try{if(!window.pywebview||!window.pywebview.api)throw new Error('Выбор файла через диалог доступен в настольной версии.');firmwarePath=await window.pywebview.api.choose_firmware();show('stlink-file',firmwarePath||'Файл не выбран.',firmwarePath?'good':'');updateButton();}catch(e){show('stlink-file',e.message,'bad');}}
async function flash(){if(!firmwarePath||!connected)return; if(!confirm('Записать выбранную прошивку во Flash STM32L152RET6, проверить запись и выполнить Reset?'))return;el('stlink-flash').disabled=true;show('stlink-status','Идёт прошивка. Не отключайте USB и питание платы…','warn');try{const r=await window.pywebview.api.flash(firmwarePath);show('stlink-status',r.ok?'Прошивка и проверка завершены успешно.':r.message,r.ok?'good':'bad');log(r.message);if(r.ok)connected=true;}catch(e){show('stlink-status',e.message,'bad');}finally{updateButton();}}
window.addEventListener('pywebviewready',check);
document.addEventListener('DOMContentLoaded',()=>{el('stlink-check')?.addEventListener('click',check);el('stlink-select')?.addEventListener('click',choose);el('stlink-flash')?.addEventListener('click',flash);});
})();
