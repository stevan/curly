// A refusal (D13): a diagnostic with a position, raised where it is found
// and never kept in the tree (D29). This is the one class in the compiler;
// it plays the part of `die`.
import type { Pos } from './ast.ts';

export class CompileError extends Error {
    readonly line: number;
    readonly col: number;
    // Which of the program's files (step 18a), when it is not the main one.
    readonly file: number;
    // And that file's path, when the loader knows it and the driver does
    // not yet: a refusal made while the modules are being read.
    path?: string;
    constructor(message: string, line: number, col: number, file = 0) {
        super(message);
        this.line = line;
        this.col = col;
        this.file = file;
    }
}

export const refuse = (message: string, pos: Pos): never => {
    throw new CompileError(message, pos.line, pos.col, pos.file ?? 0);
};
