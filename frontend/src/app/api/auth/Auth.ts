import axios from 'axios';

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
});

export async function Auth(
  cpf:string,data:string
): Promise<void> {
  const res = await api.post(
    '/nova-senha',{cpf,data}
  );
   return res.data;
}
