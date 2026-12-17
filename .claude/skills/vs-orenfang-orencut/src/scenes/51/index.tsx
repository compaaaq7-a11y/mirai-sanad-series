import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {SplitCompareSlider, splitCompareDefaults, splitCompareSchema} from './SplitCompareSlider';
import {meta} from './split-compare-slider';

function Root() {
  return <>
    <Composition {...meta} component={SplitCompareSlider} schema={splitCompareSchema}
      id="Motion51" defaultProps={splitCompareDefaults} />
    <Composition {...meta} component={SplitCompareSlider} schema={splitCompareSchema}
      id="Motion51Alpha" defaultProps={{...splitCompareDefaults, transparent: true}} />
  </>;
}
registerRoot(Root);
