(function(root){
  'use strict';
  function choiceArt(stage,index){
    if(!Number.isInteger(stage)||stage<0||stage>4||!Number.isInteger(index)||index<0||index>8)return '';
    const x=(index%3)*512,y=Math.floor(index/3)*1024/3;
    return `<svg class="choice-art" viewBox="${x} ${y} 512 ${1024/3}" aria-hidden="true" focusable="false"><image href="assets/choices-stage-${stage+1}-v1.png" width="1536" height="1024"/></svg>`;
  }
  if(typeof module!=='undefined'&&module.exports)module.exports={choiceArt};else root.choiceArt=choiceArt;
})(typeof window!=='undefined'?window:globalThis);
