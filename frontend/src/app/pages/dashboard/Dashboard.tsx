import { useState } from "react";
import { Link } from "react-router-dom";
import { useUsuarioLogado } from "../../shared/hooks";

export const Dashboard = () => {
    const [contador, setContador] = useState(0);


    const { nomeDoUsuario, logout } = useUsuarioLogado();

    return (
        <div>

            <p>Contador: {contador}</p>
            <button onClick={() => setContador(contador + 1)}>Somar</button>

            <button onClick={() => logout()}>logout</button>
            <p>Dashboard</p>
            <p>{nomeDoUsuario}</p>
            <Link to={'/login'}>Login</Link>
        </div>
    );
}