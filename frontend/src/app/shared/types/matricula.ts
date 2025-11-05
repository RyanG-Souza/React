// src/types/matricula.ts

export interface AlunoData {
  foto: string;
  nome: string;
  escola: string;
  turmaAtual: string;
  turmaProx: string;
  
}

export const STEPS: string[] = [
  'Confirmar Contatos do Aluno',
  'Confirmar Dados Socio-econômicos',
  'Confirmar Escola'
];

