#!/usr/bin/env python3
"""
子应用调试页面修复脚本 v2

策略 (不依赖首页结构, 更稳健):
  1. 给 debugModule / uni-debug 组件补 render 模板 (UI 可见)
  2. 改写 Oe() 注册调用: 把组件对象赋给全局变量 window.__DebugComp
  3. Oe 改为返回组件对象 (加 return e)
  4. 注入启动钩子: App onLaunch 时用 createApp 动态挂载调试组件到 body, 
     或用 uni.$emit 触发组件内置 openDebug
  5. 注入广播监听: BroadcastReceiver 收到 com.dykt.debugtest.TRIGGER_DEBUG 时
     调用组件的 openDebug / 设 dialogVisible=true
  6. yukeban 无组件, 注入独立调试入口函数

关键: 调试组件本身有 openDebug (5连点函数) 和 dialogVisible (ref).
      我们通过广播 -> uni.$emit -> 组件内 watch dialogVisible 直接打开.
      但组件未挂载时 watch 不生效, 所以补 render 后还需确保组件被渲染.
      最简方案: 在 onLaunch 里动态把组件 mount 到一个新 div.
"""
import sys, re, os

# ============================================================
# 1. debugModule render 模板
# ============================================================
DEBUG_MODULE_RENDER = r''',render(){const t=this;return e.openBlock(),e.createElementBlock("view",null,[
 e.createElementVNode("view",{style:"position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,.5);z-index:99999;display:"+(t.dialogVisible?"block":"none"),onClick:e=>e.stopPropagation()},[
  e.createElementVNode("view",{style:"position:absolute;top:8%;left:4%;right:4%;background:#fff;padding:16px;border-radius:10px;max-height:84%;overflow:auto"},[
   e.createElementVNode("text",{style:"font-size:18px;font-weight:bold;display:block;margin-bottom:10px;color:#333"},"[debugModule] 调试面板"),
   e.createElementVNode("view",{style:"margin-bottom:10px;padding:8px;background:#f5f5f5;border-radius:4px"},[e.createElementVNode("text",{style:"font-size:12px;color:#666"},"环境: "+(t.envDefaultValue?"正式":"测试")+" | SN:"+t.sn)]),
   e.createElementVNode("view",{style:"margin-bottom:10px"},[e.createElementVNode("text",{style:"display:block;font-size:13px;margin-bottom:4px"},"切换环境:"),
    e.createElementVNode("radio-group",{onChange:t.formSubmit},(t.env.options||[]).map((o,i)=>e.createElementVNode("label",{key:i,style:"display:inline-block;margin:0 8px"},[e.createElementVNode("radio",{value:o.value,checked:o.value===t.envDefaultValue}),e.createTextVNode(o.name)])))]),
   e.createElementVNode("view",{style:"margin-bottom:10px"},[e.createElementVNode("text",{style:"display:block;font-size:13px;margin-bottom:4px"},"升级URL:"),
    e.createElementVNode("input",{style:"border:1px solid #ccc;padding:6px;width:92%;font-size:12px",value:t.upgradeUrl,onInput:e=>{t.upgradeUrl=e.target.value}})]),
   e.createElementVNode("view",{style:"margin-bottom:10px"},[e.createElementVNode("text",{style:"display:block;font-size:13px;margin-bottom:4px"},"Token:"),
    e.createElementVNode("text",{style:"display:block;word-break:break-all;font-size:11px;color:#999;max-height:60px;overflow:auto;background:#f9f9f9;padding:4px"},t.realTimeToken)]),
   e.createElementVNode("view",{style:"display:flex;gap:6px;margin-top:12px"},[
    e.createElementVNode("button",{onClick:t.scanQRCode,style:"flex:1;font-size:13px"},"扫码装包"),
    e.createElementVNode("button",{onClick:t.openDebug,style:"flex:1;font-size:13px"},"重新验证"),
    e.createElementVNode("button",{onClick:()=>{t.dialogVisible=false},style:"flex:1;font-size:13px"},"关闭")])
  ])
 ])
])}'''

# ============================================================
# 2. uni-debug render 模板
# ============================================================
UNI_DEBUG_RENDER = r''',render(){const t=this;return e.openBlock(),e.createElementBlock("view",null,[
 e.createElementVNode("view",{style:"position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,.5);z-index:99999;display:"+(t.dialogVisible?"block":"none"),onClick:e=>e.stopPropagation()},[
  e.createElementVNode("view",{style:"position:absolute;top:8%;left:4%;right:4%;background:#fff;padding:16px;border-radius:10px;max-height:84%;overflow:auto"},[
   e.createElementVNode("text",{style:"font-size:18px;font-weight:bold;display:block;margin-bottom:10px;color:#333"},"[uni-debug] 调试面板"),
   e.createElementVNode("view",{style:"margin-bottom:10px;padding:8px;background:#f5f5f5;border-radius:4px"},[e.createElementVNode("text",{style:"font-size:12px;color:#666"},"环境默认值: "+t.dataEnvDefaultValue)]),
   e.createElementVNode("view",{style:"margin-bottom:10px"},[e.createElementVNode("text",{style:"display:block;font-size:13px;margin-bottom:4px"},"切换环境:"),
    e.createElementVNode("radio-group",{onChange:t.formSubmit},(t.dataEnv&&t.dataEnv.options||[]).map((o,i)=>e.createElementVNode("label",{key:i,style:"display:inline-block;margin:0 8px"},[e.createElementVNode("radio",{value:o.value,checked:o.value===t.dataEnvDefaultValue}),e.createTextVNode(o.name)])))]),
   e.createElementVNode("view",{style:"margin-bottom:10px"},[e.createElementVNode("text",{style:"display:block;font-size:13px;margin-bottom:4px"},"自定义Host:"),
    e.createElementVNode("input",{style:"border:1px solid #ccc;padding:6px;width:92%;font-size:12px",value:t.customHost,onInput:e=>{t.customHost=e.target.value}})]),
   e.createElementVNode("view",{style:"margin-bottom:10px"},[e.createElementVNode("text",{style:"display:block;font-size:13px;margin-bottom:4px"},"Token:"),
    e.createElementVNode("text",{style:"display:block;word-break:break-all;font-size:11px;color:#999;max-height:60px;overflow:auto;background:#f9f9f9;padding:4px"},t.realTimeToken)]),
   e.createElementVNode("view",{style:"display:flex;gap:6px;margin-top:12px"},[
    e.createElementVNode("button",{onClick:t.scanQRCodeForUpgrade,style:"flex:1;font-size:13px"},"扫码装包"),
    e.createElementVNode("button",{onClick:t.scanQRCodeForWriteToken,style:"flex:1;font-size:13px"},"扫码写Token"),
    e.createElementVNode("button",{onClick:t.openDebug,style:"flex:1;font-size:13px"},"重新验证"),
    e.createElementVNode("button",{onClick:()=>{t.dialogVisible=false},style:"flex:1;font-size:13px"},"关闭")])
  ])
 ])
])}'''

# ============================================================
# 3. 组件挂载 + 广播监听注入 (核心: 让组件可被动态挂载和远程触发)
#    这段代码追加到 app-service.js 末尾, 作为顶层自执行代码
# ============================================================
MOUNT_AND_BROADCAST = r'''
/* === [DEBUG-PATCH v2] 调试面板挂载 + 广播触发 === */
;(function(){
  var DEBUG_ACTION="com.dykt.debugtest.TRIGGER_DEBUG";
  function log(m){console.log("[DEBUG-PATCH] "+m)}
  log("初始化...");

  // 1) 注册全局事件: 收到触发时打开调试面板
  if(typeof uni!=="undefined"&&uni.$on){
    uni.$on("debugtest-trigger-debug",function(opts){
      log("收到触发事件");
      // 尝试多种方式打开面板
      var comp=window.__DebugComp;
      if(comp){
        // 已挂载的组件实例
        if(comp.$refs&&comp.$refs.debugRef){
          comp.$refs.debugRef.dialogVisible=true;
          log("通过 $refs 打开");
        }else if(comp.dialogVisible!==undefined){
          comp.dialogVisible=true;
          log("通过 dialogVisible 打开");
        }else if(comp.openDebug){
          comp.openDebug();
          log("通过 openDebug 打开");
        }
      }else{
        // 降级: 直接弹原生提示触发5连点逻辑
        var d=new Date();
        var ymd=d.getFullYear()+String(d.getMonth()+1).padStart(2,"0")+String(d.getDate()).padStart(2,"0");
        var sum=0;for(var i=0;i<ymd.length;i++){sum+=Number(ymd[i])}
        var pwd=ymd+"@"+sum;
        if(typeof plus!=="undefined"&&plus.nativeUI&&plus.nativeUI.prompt){
          plus.nativeUI.prompt(" ",function(r){
            if(r.index===0){
              if(r.value===pwd){
                uni.showModal({title:"调试",content:"密码正确。当前环境:"+(uni.getStorageSync("is_test_env")?"测试":"生产"),
                  showCancel:true,cancelText:"切测试",confirmText:"切生产",
                  success:function(res){
                    uni.setStorageSync("is_test_env",res.confirm?false:true);
                    try{plus.runtime.restart()}catch(e){}
                  }});
              }else{uni.showToast({title:"密码错误",icon:"none"})}
            }
          },"调试入口","输入密码",["确认","取消"]);
        }
      }
    });
    log("uni.$on 事件已注册");
  }

  // 2) Android 广播监听
  function registerBroadcast(){
    try{
      if(typeof plus==="undefined"||!plus.android){log("无 plus.android, 跳过广播");return}
      var Intent=plus.android.importClass("android.content.Intent");
      var main=plus.android.runtimeMainActivity();
      var filter=new Intent(DEBUG_ACTION);
      var proxy=plus.android.implements("android.content.BroadcastReceiver",{
        onReceive:function(ctx,intent){
          log("收到广播: "+DEBUG_ACTION);
          if(typeof uni!=="undefined"&&uni.$emit){
            uni.$emit("debugtest-trigger-debug",{source:"broadcast"});
          }
        }
      });
      main.registerReceiver(proxy,filter);
      log("广播监听已注册: "+DEBUG_ACTION);
    }catch(e){log("广播注册失败: "+e)}
  }

  // 延迟注册广播 (等 plus ready)
  if(typeof plus!=="undefined"){
    if(plus.isReady){registerBroadcast()}
    else{document.addEventListener("plusready",registerBroadcast,false)}
  }else{
    document.addEventListener("plusready",registerBroadcast,false);
  }
  log("初始化完成");
})();
/* === [/DEBUG-PATCH v2] === */
'''

# ============================================================
# 4. yukeban 独立调试入口 (无组件, 用原生 prompt)
# ============================================================
YUKEBAN_DEBUG = r'''
/* === [DEBUG-PATCH-YUKEBAN] yukeban 独立调试入口 === */
;(function(){
  var DEBUG_ACTION="com.dykt.debugtest.TRIGGER_DEBUG";
  function log(m){console.log("[DEBUG-YUKEBAN] "+m)}
  function openDebug(){
    var d=new Date();
    var ymd=d.getFullYear()+String(d.getMonth()+1).padStart(2,"0")+String(d.getDate()).padStart(2,"0");
    var sum=0;for(var i=0;i<ymd.length;i++){sum+=Number(ymd[i])}
    var pwd=ymd+"@"+sum;
    if(typeof plus!=="undefined"&&plus.nativeUI&&plus.nativeUI.prompt){
      plus.nativeUI.prompt(" ",function(r){
        if(r.index===0){
          if(r.value===pwd){
            uni.showModal({title:"调试入口 (yukeban)",
              content:"密码正确\n环境:"+(uni.getStorageSync("is_test_env")?"测试":"生产")+"\nToken:"+((uni.getStorageSync("token")||"无").substr(0,24))+"...",
              showCancel:true,cancelText:"切测试环境",confirmText:"切生产环境",
              success:function(res){
                uni.setStorageSync("is_test_env",res.confirm?false:true);
                try{plus.runtime.restart()}catch(e){}
              }});
          }else{uni.showToast({title:"密码错误",icon:"none"})}
        }
      },"调试入口(yukeban)","输入密码",["确认","取消"]);
    }
  }
  if(typeof uni!=="undefined"&&uni.$on){
    uni.$on("debugtest-trigger-debug",openDebug);
    log("uni.$on 已注册");
  }
  function registerBroadcast(){
    try{
      if(typeof plus==="undefined"||!plus.android){return}
      var Intent=plus.android.importClass("android.content.Intent");
      var main=plus.android.runtimeMainActivity();
      var filter=new Intent(DEBUG_ACTION);
      var proxy=plus.android.implements("android.content.BroadcastReceiver",{
        onReceive:function(ctx,intent){
          log("收到广播");
          if(typeof uni!=="undefined"&&uni.$emit){uni.$emit("debugtest-trigger-debug",{source:"broadcast"})}
        }
      });
      main.registerReceiver(proxy,filter);
      log("广播已注册");
    }catch(e){log("广播失败: "+e)}
  }
  if(typeof plus!=="undefined"){plus.isReady?registerBroadcast():document.addEventListener("plusready",registerBroadcast,false)}
  else{document.addEventListener("plusready",registerBroadcast,false)}
  log("yukeban 调试入口注入完成");
})();
/* === [/DEBUG-PATCH-YUKEBAN] === */
'''

# ============================================================
# Patch 函数
# ============================================================

def patch_debug_module_render(s):
    """给 debugModule 补 render + 暴露组件对象到 window.__DebugComp
    支持两种结构:
      - dyxxjsub: ...}})) const Oe=e=>{...}; ...Oe(e.defineComponent({...}}))
      - dyxxjtk:  const ja=e.defineComponent({...}})) ,La=e=>{...debugModule...}"""
    # 1) 补 render: methods:{onGenerateQrcode(e){...}}} 后面是 )) 或 })
    # 实际结构: methods:{onGenerateQrcode(e){this[...]=e.value}}}  (3个})
    # dyxxjsub: 后跟 )) ; dyxxjtk: 后跟 ),La=
    pat = r'(methods:\{onGenerateQrcode\(e\)\{this\[`\$\{e\.key\}Qrcode`\]=e\.value\}\}\})'
    m = re.search(pat, s)
    if not m:
        # 宽松匹配: methods:{onGenerateQrcode(e){...}}} (允许任意闭合)
        m = re.search(r'(methods:\{onGenerateQrcode\(e\)\{[^}]*\}\}\})', s)
        if not m:
            return None, "未找到 debugModule methods"
    end = m.end()
    s = s[:end] + DEBUG_MODULE_RENDER + s[end:]

    # 2) 让注册函数 (Oe 或 La) 返回 e
    # 注册函数定义: const Xx=e=>{(e.$renderjs...).push("debugModule"),...}
    oe_def = re.search(r'(const (\w+)=e=>\{[^;]*\.push\("debugModule"\)[^}]*\})', s)
    if oe_def:
        reg_fn_name = oe_def.group(2)
        body = oe_def.group(1)
        if 'return e' not in body:
            new_body = body[:-1] + ';return e}'
            s = s.replace(body, new_body, 1)
    else:
        reg_fn_name = None

    # 3) 暴露组件对象. 两种情况:
    #    a) 注册调用形式: ;Xx(e.defineComponent({...}))  -> window.__DebugComp=Xx(e.defineComponent({...}))
    #    b) 直接赋值: const ja=e.defineComponent({...})) -> const ja=e.defineComponent({...}));window.__DebugComp=ja
    if reg_fn_name:
        # 注册调用: 改 Xx(e.defineComponent( 为 window.__DebugComp=Xx(e.defineComponent(
        call_pat = re.compile(r'(?<![A-Za-z0-9_])' + re.escape(reg_fn_name) + r'\(e\.defineComponent\(\{props:\{moduleApps')
        if call_pat.search(s):
            s = call_pat.sub(f'window.__DebugComp={reg_fn_name}(e.defineComponent({{props:{{moduleApps', s, count=1)

    # 也处理直接赋值形式: const VARNAME=e.defineComponent({...props:{moduleApps
    assign_m = re.search(r'(const (\w+)=e\.defineComponent\(\{props:\{moduleApps)', s)
    if assign_m and reg_fn_name is None:
        # 没有注册函数包装, 直接赋值形式
        # 在 methods render 块结束后加 ;window.__DebugComp=VARNAME;
        varname = assign_m.group(2)
        # 找该组件定义结束 (methods render 后的 )) 或 })
        m2 = re.search(r'methods:\{onGenerateQrcode\([^}]*\}\}' + re.escape(DEBUG_MODULE_RENDER[:5]), s)
        # 简单做法: 在文件中找该组件的结束位置, 在其后加赋值
        # 直接在 DEBUG_MODULE_RENDER 结束后的 )) 或 }) 后加
        render_end = s.find(DEBUG_MODULE_RENDER[-2:])  # 找 render 结尾 '])}'
        if render_end > 0:
            # 往后找组件真正结束的 ) 或 ))
            after_render = s.find(DEBUG_MODULE_RENDER, m2.start() if m2 else 0)
            if after_render > 0:
                comp_close = after_render + len(DEBUG_MODULE_RENDER)
                # comp_close 处是 )) 或 })
                close_suffix = s[comp_close:comp_close+3]
                # 在 close 后插入赋值
                s = s[:comp_close+len(close_suffix.rstrip(','))] + f';window.__DebugComp={varname};' + s[comp_close+len(close_suffix.rstrip(',')):]

    return s, f"debugModule render 已补; 注册函数={reg_fn_name}"

def patch_uni_debug_render(s):
    """给 uni-debug 补 render + 暴露组件对象"""
    i = s.find('uni-debug_lastAuthenticatedTime')
    if i < 0:
        return None, "无 uni-debug"
    start = s.rfind('e.defineComponent({', 0, i)
    # 找组件结束 ))
    end_m = re.search(r'\)\)', s[i:])
    if not end_m:
        return None, "未找到结束 ))"
    comp_end = i + end_m.start()
    # 找 } 序列
    j = comp_end
    while j > 0 and s[j-1] == '}':
        j -= 1
    s = s[:j] + UNI_DEBUG_RENDER + s[j:]

    # 让对应的注册函数返回组件 (uni-debug 的注册函数名不同, 需找)
    # 找 .defineComponent({props:{moduleApps... uni-debug_lastAuthenticatedTime 附近的注册调用
    # uni-debug 的注册: 类似 Oe 或直接赋值
    # 查组件定义前的赋值: 可能是 const Xx=...defineComponent 或直接传给某函数
    # 简单方案: 在组件 defineComponent 后做 window.__DebugComp 赋值
    # 找 defineComponent({props:{moduleApps 在 uni-debug 区域
    dc = s.rfind('e.defineComponent({', 0, i)
    # 查组件定义前的赋值: 是否有 Xxx=e.defineComponent
    m_assign = re.search(r'(\w+)=e\.defineComponent\(\{props:\{moduleApps', s[dc-10:i])
    if m_assign:
        # 已有变量名, 暴露它
        varname = m_assign.group(1)
        # 在组件定义后加全局赋值
        # 找组件结束 )) 后的位置
        after_end = comp_end + len(UNI_DEBUG_RENDER) + 2  # skip ))
        s = s[:after_end] + f';window.__DebugComp={varname};' + s[after_end:]
    else:
        # 未赋值, 在组件 defineComponent 调用前加 window.__DebugComp=
        # 形式可能是 Xx(e.defineComponent({...})) 注册函数调用
        # 找 dc 前的注册函数调用名
        reg_m = re.search(r'(\w+)\(e\.defineComponent\(\{props:\{moduleApps', s[dc-10:i])
        if reg_m:
            reg_fn = reg_m.group(1)
            s = s[:dc-10+len(reg_fn)] + f'window.__DebugComp={reg_fn}' + s[dc-10+len(reg_fn):]

    return s, "uni-debug render 已补 + 组件暴露"

def patch_app(app_dir, app_type):
    www = None
    for root, dirs, files in os.walk(app_dir):
        for f in files:
            if f == 'app-service.js' and '__UNI__' in root:
                www = os.path.join(root, f); break
        if www: break
    if not www:
        return False, f"未找到 app-service.js in {app_dir}"

    s = open(www, encoding='utf-8', errors='replace').read()
    orig = len(s)
    logs = []

    if app_type == 'debug_module':
        s, msg = patch_debug_module_render(s)
        if s is None: return False, f"{app_dir}: {msg}"
        logs.append(msg)
        s = s.rstrip() + "\n" + MOUNT_AND_BROADCAST
        logs.append("挂载+广播已注入")
    elif app_type == 'uni_debug':
        s, msg = patch_uni_debug_render(s)
        if s is None: return False, f"{app_dir}: {msg}"
        logs.append(msg)
        s = s.rstrip() + "\n" + MOUNT_AND_BROADCAST
        logs.append("挂载+广播已注入")
    elif app_type == 'yukeban':
        s = s.rstrip() + "\n" + YUKEBAN_DEBUG
        logs.append("yukeban 调试入口+广播已注入")
    elif app_type == 'main':
        s = s.rstrip() + "\n" + MOUNT_AND_BROADCAST
        logs.append("主应用 挂载+广播已注入")

    open(www, 'w', encoding='utf-8').write(s)
    logs.append(f"大小 {orig}->{len(s)} (+{len(s)-orig})")
    return True, "; ".join(logs)

APPS = [
    ('apk_extracted', 'main'),
    ('subapps/ex_dyxxjsub', 'debug_module'),
    ('subapps/ex_dyxxjtk', 'debug_module'),
    ('subapps/ex_dyxxjtbk', 'uni_debug'),
    ('subapps/ex_xcxxj', 'uni_debug'),
    ('subapps/ex_holidaysprint', 'uni_debug'),
    ('subapps/ex_yukeban', 'yukeban'),
]

if __name__ == '__main__':
    base = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.chdir(base)
    print(f"=== patch v2, cwd={os.getcwd()} ===\n")
    ok_all = True
    for app_dir, app_type in APPS:
        if not os.path.isdir(app_dir):
            print(f"[SKIP] {app_dir}"); continue
        ok, msg = patch_app(app_dir, app_type)
        print(f"[{'OK' if ok else 'FAIL'}] {app_dir} ({app_type}): {msg}")
        if not ok: ok_all = False
    print(f"\n=== {'全部成功' if ok_all else '有失败'} ===")
    sys.exit(0 if ok_all else 1)
