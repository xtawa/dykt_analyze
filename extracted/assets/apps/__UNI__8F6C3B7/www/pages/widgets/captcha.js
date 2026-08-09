"use weex:vue";

if (typeof Promise !== 'undefined' && !Promise.prototype.finally) {
  Promise.prototype.finally = function(callback) {
    const promise = this.constructor
    return this.then(
      value => promise.resolve(callback()).then(() => value),
      reason => promise.resolve(callback()).then(() => {
        throw reason
      })
    )
  }
};

if (typeof uni !== 'undefined' && uni && uni.requireGlobal) {
  const global = uni.requireGlobal()
  ArrayBuffer = global.ArrayBuffer
  Int8Array = global.Int8Array
  Uint8Array = global.Uint8Array
  Uint8ClampedArray = global.Uint8ClampedArray
  Int16Array = global.Int16Array
  Uint16Array = global.Uint16Array
  Int32Array = global.Int32Array
  Uint32Array = global.Uint32Array
  Float32Array = global.Float32Array
  Float64Array = global.Float64Array
  BigInt64Array = global.BigInt64Array
  BigUint64Array = global.BigUint64Array
};


(()=>{var d=Object.create;var u=Object.defineProperty;var g=Object.getOwnPropertyDescriptor;var y=Object.getOwnPropertyNames;var w=Object.getPrototypeOf,b=Object.prototype.hasOwnProperty;var v=(e,t)=>()=>(t||e((t={exports:{}}).exports,t),t.exports);var P=(e,t,o,s)=>{if(t&&typeof t=="object"||typeof t=="function")for(let a of y(t))!b.call(e,a)&&a!==o&&u(e,a,{get:()=>t[a],enumerable:!(s=g(t,a))||s.enumerable});return e};var p=(e,t,o)=>(o=e!=null?d(w(e)):{},P(t||!e||!e.__esModule?u(o,"default",{value:e,enumerable:!0}):o,e));var l=v((B,_)=>{_.exports=Vue});var n=p(l());var r=p(l());var k="onBackPress";var C=e=>(t,o=(0,r.getCurrentInstance)())=>{!r.isInSSRComponentSetup&&(0,r.injectHook)(e,t,o)};var m=C(k);var f=(e,t)=>{let o=e.__vccOpts||e;for(let[s,a]of t)o[s]=a;return o};var h=(0,n.defineComponent)({__name:"captcha",setup(e){m(s=>{s.from==="backbutton"&&uni.$emit("realHumanVerifyResult",{state:"reject",data:null})});let o=s=>{let a=s.detail.data[0];a==="close"?(uni.$emit("realHumanVerifyResult",{state:"reject",data:null}),uni.navigateBack()):a.errorCode?(uni.showToast({title:a.errorMessage,icon:"none",duration:2e3}),uni.$emit("realHumanVerifyResult",{state:"reject",data:null}),setTimeout(()=>{uni.navigateBack()},2e3)):(uni.$emit("realHumanVerifyResult",{state:"resolve",data:a}),uni.navigateBack())};return(s,a)=>((0,n.openBlock)(),(0,n.createElementBlock)("scroll-view",{scrollY:!0,showScrollbar:!0,enableBackToTop:!0,bubble:"true",style:{flexDirection:"column"}},[(0,n.createElementVNode)("u-web-view",{class:"webview",src:`/hybrid/html/captcha.html?appid=${(0,n.unref)(2064456562)}`,"on:onPostMessage":o},null,40,["src"])]))}}),A={webview:{"":{flex:1}}},c=f(h,[["styles",[A]]]);var i=plus.webview.currentWebview();if(i){let e=parseInt(i.id),t="pages/widgets/captcha",o={};try{o=JSON.parse(i.__query__)}catch(a){}c.mpType="page";let s=Vue.createPageApp(c,{$store:getApp({allowDefault:!0}).$store,__pageId:e,__pagePath:t,__pageQuery:o});s.provide("__globalStyles",Vue.useCssStyles([...__uniConfig.styles,...c.styles||[]])),s.mount("#root")}})();
