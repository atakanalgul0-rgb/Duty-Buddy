import { webview } from '@kit.ArkWeb';
import { abilityAccessCtrl, common } from '@kit.AbilityKit';
import { picker, fileIo as fs } from '@kit.CoreFileKit';
import { util } from '@kit.ArkTS';
import { BusinessError } from '@kit.BasicServicesKit';

// The web app calls window.DutyShell.saveFile(name, base64). The phone asks where to save and writes the file.
class DutyShell {
  private controller: webview.WebviewController;
  private context: common.UIAbilityContext;

  constructor(controller: webview.WebviewController, context: common.UIAbilityContext) {
    this.controller = controller;
    this.context = context;
  }

  private answer(ok: boolean, why: string): void {
    this.controller.runJavaScript(`window.dutyShellSaved&&window.dutyShellSaved(${ok},'${why}')`)
      .catch((err: BusinessError) => {
        console.error(`DutyShell answer failed: ${err.code}`);
      });
  }

  saveFile(name: string, base64: string): void {
    const options = new picker.DocumentSaveOptions();
    options.newFileNames = [name];
    new picker.DocumentViewPicker(this.context).save(options).then((uris: Array<string>) => {
      if (!uris || uris.length === 0) {
        this.answer(false, 'cancel');
        return;
      }
      const bytes: Uint8Array = new util.Base64Helper().decodeSync(base64);
      const data: ArrayBuffer = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength) as ArrayBuffer;
      const file = fs.openSync(uris[0], fs.OpenMode.READ_WRITE);
      try {
        fs.writeSync(file.fd, data);
      } finally {
        fs.closeSync(file);
      }
      this.answer(true, '');
    }).catch((err: BusinessError) => {
      console.error(`DutyShell save failed: ${err.code} ${err.message}`);
      this.answer(false, 'error');
    });
  }
}

@Entry
@Component
struct Index {
  controller: webview.WebviewController = new webview.WebviewController();
  shell: DutyShell = new DutyShell(this.controller, getContext(this) as common.UIAbilityContext);

  aboutToAppear() {
    try {
      let ctx = getContext(this) as common.UIAbilityContext;
      abilityAccessCtrl.createAtManager().requestPermissionsFromUser(ctx,
        ['ohos.permission.CAMERA', 'ohos.permission.MICROPHONE']);
    } catch (e) {}
  }

  build() {
    Column() {
      Web({ src: 'https://atakanalgul0-rgb.github.io/Duty-Buddy/', controller: this.controller })
        .javaScriptAccess(true)
        .javaScriptProxy({
          object: this.shell,
          name: 'DutyShell',
          methodList: ['saveFile'],
          controller: this.controller
        })
        .domStorageAccess(true)
        .databaseAccess(true)
        .fileAccess(true)
        .mediaPlayGestureAccess(false) // the muted opening film may start by itself (rule 31)
        .onPermissionRequest((event) => {
          if (event) {
            event.request.grant(event.request.getAccessibleResource());
          }
        })
        .backgroundColor('#0D4D47') // the green of the opening film, so no white flash while the page loads
        .width('100%')
        .height('100%')
    }
    .backgroundColor('#0D4D47')
    .width('100%')
    .height('100%')
  }
}
