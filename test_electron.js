const { app, BrowserWindow } = require('electron');
console.log('>>> app type at init:', typeof app);
app.whenReady().then(() => {
  console.log('>>> APP READY!');
  app.quit();
});
