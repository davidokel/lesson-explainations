import React from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame, interpolate} from 'remotion';
function Verb(){
  const frame=useCurrentFrame();
  const rise=interpolate(frame,[0,18,42,70,95],[0,0,-55,0,0]);
  return <AbsoluteFill style={{background:'#fff8e9',color:'#192046',
      alignItems:'center',justifyContent:'center',font:'bold 56px sans-serif'}}>
    <div>The fox <span style={{display:'inline-block',borderRadius:18,
      padding:'5px 20px',background:'#ffd55e',transform:'translateY('+rise+'px)'}}>jumps</span> over the log.</div>
  </AbsoluteFill>;
}
registerRoot(()=> <Composition id="Verb" component={Verb} width={960} height={480}
  durationInFrames={96} fps={24}/>);
