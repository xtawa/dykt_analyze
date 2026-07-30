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


(()=>{var g=Object.create;var s=Object.defineProperty;var x=Object.getOwnPropertyDescriptor;var u=Object.getOwnPropertyNames;var b=Object.getPrototypeOf,m=Object.prototype.hasOwnProperty;var h=(e,t)=>()=>(t||e((t={exports:{}}).exports,t),t.exports);var _=(e,t,r,i)=>{if(t&&typeof t=="object"||typeof t=="function")for(let o of u(t))!m.call(e,o)&&o!==r&&s(e,o,{get:()=>t[o],enumerable:!(i=x(t,o))||i.enumerable});return e};var y=(e,t,r)=>(r=e!=null?g(b(e)):{},_(t||!e||!e.__esModule?s(r,"default",{value:e,enumerable:!0}):r,e));var d=h((S,f)=>{f.exports=Vue});var n=y(d()),v={data(){return{config:{title:"",content:""}}},onLoad(e){this.config.title=decodeURIComponent(e.title||""),this.config.content=decodeURIComponent(e.content||""),this.eventChannel=this.getOpenerEventChannel()},onBackPress(e){e.from==="backbutton"&&this.eventChannel.emit("cancel")},methods:{cancel(){this.eventChannel.emit("cancel"),uni.navigateBack()},confirm(){this.eventChannel.emit("confirm"),uni.navigateBack()}}},C={container:{"":{flex:1,alignItems:"center",justifyContent:"center"}},box:{".container ":{width:"220rpx",paddingTop:"23rpx",backgroundColor:"#ffffff",borderRadius:"8rpx"}},title:{".container .box ":{paddingTop:0,paddingRight:"10rpx",paddingBottom:0,paddingLeft:"10rpx",lineHeight:"16rpx",fontSize:"12rpx",fontWeight:"bold",color:"#222222",textAlign:"center"}},content:{".container .box ":{marginTop:"8rpx",paddingTop:0,paddingRight:"10rpx",paddingBottom:0,paddingLeft:"10rpx",lineHeight:"14rpx",fontSize:"10rpx",color:"#666666",textAlign:"center"}},operation:{".container .box ":{display:"flex",flexDirection:"row",marginTop:"24rpx",borderTopWidth:1,borderTopStyle:"solid",borderTopColor:"#eeeeee"}},btn:{".container .box .operation ":{flex:1,lineHeight:"39rpx",textAlign:"center",fontSize:"12rpx"},".container .box .operation .cancel":{color:"#222222"},".container .box .operation .confirm":{color:"#0076B6",fontWeight:"bold",borderLeftWidth:1,borderLeftStyle:"solid",borderLeftColor:"#eeeeee"}}},k=(e,t)=>{let r=e.__vccOpts||e;for(let[i,o]of t)r[i]=o;return r};function w(e,t,r,i,o,c){return(0,n.openBlock)(),(0,n.createElementBlock)("scroll-view",{scrollY:!0,showScrollbar:!0,enableBackToTop:!0,bubble:"true",style:{flexDirection:"column"}},[(0,n.createElementVNode)("view",{class:"container"},[(0,n.createElementVNode)("view",{class:"box"},[o.config.title?((0,n.openBlock)(),(0,n.createElementBlock)("u-text",{key:0,class:"title"},(0,n.toDisplayString)(o.config.title),1)):(0,n.createCommentVNode)("",!0),o.config.content?((0,n.openBlock)(),(0,n.createElementBlock)("u-text",{key:1,class:"content"},(0,n.toDisplayString)(o.config.content),1)):(0,n.createCommentVNode)("",!0),(0,n.createElementVNode)("view",{class:"operation"},[(0,n.createElementVNode)("u-text",{class:"btn cancel",onClick:t[0]||(t[0]=(...a)=>c.cancel&&c.cancel(...a))},"\u53D6\u6D88"),(0,n.createElementVNode)("u-text",{class:"btn confirm",onClick:t[1]||(t[1]=(...a)=>c.confirm&&c.confirm(...a))},"\u786E\u5B9A")])])])])}var l=k(v,[["render",w],["styles",[C]]]);var p=plus.webview.currentWebview();if(p){let e=parseInt(p.id),t="pages/confirm",r={};try{r=JSON.parse(p.__query__)}catch(o){}l.mpType="page";let i=Vue.createPageApp(l,{$store:getApp({allowDefault:!0}).$store,__pageId:e,__pagePath:t,__pageQuery:r});i.provide("__globalStyles",Vue.useCssStyles([...__uniConfig.styles,...l.styles||[]])),i.mount("#root")}})();
