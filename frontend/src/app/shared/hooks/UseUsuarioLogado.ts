import { useContext } from "react"
import { UsuarioLogadoContext } from "../contexts"

export const useUsuarioLogado = () =>
{
    const retorno = useContext(UsuarioLogadoContext)
    return retorno;
}