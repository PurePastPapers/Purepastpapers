import { createMarkingHandler } from './handler.ts';

Deno.serve(createMarkingHandler(name => Deno.env.get(name)));
