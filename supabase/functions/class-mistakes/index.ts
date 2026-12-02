import { createMistakesHandler } from './handler.ts';

Deno.serve(createMistakesHandler(name => Deno.env.get(name)));
