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


(()=>{var x=Object.create;var s=Object.defineProperty;var u=Object.getOwnPropertyDescriptor;var m=Object.getOwnPropertyNames;var b=Object.getPrototypeOf,_=Object.prototype.hasOwnProperty;var h=(e,t)=>()=>(t||e((t={exports:{}}).exports,t),t.exports);var y=(e,t,r,i)=>{if(t&&typeof t=="object"||typeof t=="function")for(let n of m(t))!_.call(e,n)&&n!==r&&s(e,n,{get:()=>t[n],enumerable:!(i=u(t,n))||i.enumerable});return e};var v=(e,t,r)=>(r=e!=null?x(b(e)):{},y(t||!e||!e.__esModule?s(r,"default",{value:e,enumerable:!0}):r,e));var d=h((S,f)=>{f.exports=Vue});var o=v(d());var g=(e,t)=>{let r=e.__vccOpts||e;for(let[i,n]of t)r[i]=n;return r};var C={data(){return{config:{title:"",content:""}}},onLoad(e){this.config.title=decodeURIComponent(e.title||""),this.config.content=decodeURIComponent(e.content||""),this.eventChannel=this.getOpenerEventChannel()},onBackPress(e){e.from==="backbutton"&&this.eventChannel.emit("cancel")},methods:{cancel(){this.eventChannel.emit("cancel"),uni.navigateBack()},confirm(){this.eventChannel.emit("confirm"),uni.navigateBack()}}},w={container:{"":{flex:1,alignItems:"center",justifyContent:"center"}},box:{".container ":{width:"220rpx",paddingTop:"23rpx",backgroundColor:"#ffffff",borderRadius:"8rpx"}},title:{".container .box ":{paddingTop:0,paddingRight:"10rpx",paddingBottom:0,paddingLeft:"10rpx",lineHeight:"16rpx",fontSize:"12rpx",fontWeight:"bold",color:"#222222",textAlign:"center"}},content:{".container .box ":{marginTop:"8rpx",paddingTop:0,paddingRight:"10rpx",paddingBottom:0,paddingLeft:"10rpx",lineHeight:"14rpx",fontSize:"10rpx",color:"#666666",textAlign:"center"}},operation:{".container .box ":{display:"flex",flexDirection:"row",marginTop:"24rpx",borderTopWidth:1,borderTopStyle:"solid",borderTopColor:"#eeeeee"}},btn:{".container .box .operation ":{flex:1,lineHeight:"39rpx",textAlign:"center",fontSize:"12rpx"},".container .box .operation .cancel":{color:"#222222"},".container .box .operation .confirm":{color:"#16a83f",fontWeight:"bold",borderLeftWidth:1,borderLeftStyle:"solid",borderLeftColor:"#eeeeee"}}};function k(e,t,r,i,n,c){return(0,o.openBlock)(),(0,o.createElementBlock)("scroll-view",{scrollY:!0,showScrollbar:!0,enableBackToTop:!0,bubble:"true",style:{flexDirection:"column"}},[(0,o.createElementVNode)("view",{class:"container"},[(0,o.createElementVNode)("view",{class:"box"},[n.config.title?((0,o.openBlock)(),(0,o.createElementBlock)("u-text",{key:0,class:"title"},(0,o.toDisplayString)(n.config.title),1)):(0,o.createCommentVNode)("",!0),n.config.content?((0,o.openBlock)(),(0,o.createElementBlock)("u-text",{key:1,class:"content"},(0,o.toDisplayString)(n.config.content),1)):(0,o.createCommentVNode)("",!0),(0,o.createElementVNode)("view",{class:"operation"},[(0,o.createElementVNode)("u-text",{class:"btn cancel",onClick:t[0]||(t[0]=(...a)=>c.cancel&&c.cancel(...a))},"\u53D6\u6D88"),(0,o.createElementVNode)("u-text",{class:"btn confirm",onClick:t[1]||(t[1]=(...a)=>c.confirm&&c.confirm(...a))},"\u786E\u8BA4")])])])])}var l=g(C,[["render",k],["styles",[w]]]);var p=plus.webview.currentWebview();if(p){let e=parseInt(p.id),t="pages/widgets/confirm",r={};try{r=JSON.parse(p.__query__)}catch(n){}l.mpType="page";let i=Vue.createPageApp(l,{$store:getApp({allowDefault:!0}).$store,__pageId:e,__pagePath:t,__pageQuery:r});i.provide("__globalStyles",Vue.useCssStyles([...__uniConfig.styles,...l.styles||[]])),i.mount("#root")}})();
