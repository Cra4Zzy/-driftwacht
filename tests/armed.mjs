// Combat regression tests need a loaded gun even during the empty hangar phase.
export function arm(state){
 state.gear.sets[0].lasers[0]={sprite:0,damage:60};
 state.ammo=1000;
 state.pilotShield=1000;
 return state;
}
