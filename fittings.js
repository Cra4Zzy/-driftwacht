// Empty hardpoints are part of the hull. Resolve only equipped modules,
// keeping their real slot indices even when adjacent sockets are empty.
export function fittings(ctx,gear,heading,pixels){
 gear.sets[gear.active].lasers.forEach((module,slot)=>{
  module?.render?.(ctx,slot,heading,pixels);
 });
}
