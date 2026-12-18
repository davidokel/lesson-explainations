import {pitch} from './kit/set.js';
import {football} from './kit/sport.js';
import {flight} from './kit/flight.js';
import path from './flight_demo.json';
export function build(T,scene,camera){
 pitch(T,scene);
 return flight(T,scene,camera,{object:football(T,scene),...path});
}
