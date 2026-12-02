// Only in the emulator smoke test: exercises notifications and speech, logs results to logcat.
(function(){
  const log=(...a)=>console.log('KHATT-SMOKE '+JSON.stringify(a));
  setTimeout(async()=>{
    try{
      const C=window.Capacitor, K=window.__khatt;
      log('native',C.isNativePlatform(),C.getPlatform(),'appNATIVE',K.NATIVE);
      const LN=C.registerPlugin('LocalNotifications'), TTS=C.registerPlugin('TextToSpeech'), APP=C.registerPlugin('App');
      log('info',await APP.getInfo());
      log('perm',await LN.checkPermissions());
      try{ log('exact',await LN.checkExactNotificationSetting()); }catch(e){ log('exact-err',String(e)); }
      const st=K.state(); const now=Date.now();
      for(const id of ['alif','ba','ta','tha','jim','ha','kha','dal','dhal','ra','zay','sin','shin','sad','dad','tta','zza','ayn','ghayn','fa','qaf','kaf','lam','mim','nun','haa','waw','ya','hamza','tamarbuta','alifmaqsura']) st.letters[id]={learned:1,s:3,last:now};
      const t=new Date(now+150000); const hhmm=String(t.getHours()).padStart(2,'0')+':'+String(t.getMinutes()).padStart(2,'0');
      st.remindN={on:1,time:hhmm}; st.welcomeDone=1;
      await K.nativeRemindSync();
      const p=await LN.getPending(); log('pending',hhmm,p.notifications.length,p.notifications.slice(0,2));
      await LN.schedule({notifications:[{id:7,title:'Khaṭṭ',body:'Test: Die Erinnerung funktioniert.',schedule:{at:new Date(Date.now()+5000),allowWhileIdle:true},channelId:'khatt',smallIcon:'ic_stat_khatt',iconColor:'#1D5C70'}]});
      log('test scheduled');
      try{ log('tts-ar',await TTS.isLanguageSupported({lang:'ar'})); }catch(e){ log('tts-ar-err',String(e)); }
      try{ log('tts-langs',(await TTS.getSupportedLanguages()).languages.slice(0,40)); }catch(e){ log('tts-langs-err',String(e)); }
      try{ await TTS.speak({text:'مرحبا',lang:'ar',rate:0.8,queueStrategy:0}); log('tts-speak ok'); }catch(e){ log('tts-speak-err',String(e&&e.message||e)); }
      log('done');
    }catch(e){ log('error',String(e&&e.stack||e)); }
  },6000);
})();
