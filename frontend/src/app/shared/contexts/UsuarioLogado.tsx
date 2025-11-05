import { createContext, Dispatch, SetStateAction, useCallback, useState } from 'react';

interface IUsuarioLogadoContextData {
    nomeDoUsuario: string;
    logout: () => void;
    alteraNome: Dispatch<SetStateAction<string>>;
    alteraCpf: Dispatch<SetStateAction<string>>;
    alteraDtNasc: Dispatch<SetStateAction<string>>;
    cpfGlobal: string;
    dtNascGlobal: string;
}


export const UsuarioLogadoContext = createContext<IUsuarioLogadoContextData>({} as IUsuarioLogadoContextData);

interface UsuarioLogadoProviderProps {
    children: React.ReactNode;
}

export const UsuarioLogadoProvider: React.FC<UsuarioLogadoProviderProps> = ({ children }) => {
    const [nome, setNome] = useState('');
    const [cpf, setCpf] = useState('');
    const [dtNasc, setDtNasc] = useState('');
    // useEffect(() => {
    //     setTimeout(() => {
    //         setNome('Lucas');
    //     }, 300);
    // });

    const handleLogout = useCallback(() => {
        console.log('logout executou');
    }, []);

    return (
        <UsuarioLogadoContext value={{ nomeDoUsuario: nome, cpfGlobal: cpf, dtNascGlobal: dtNasc, logout: handleLogout, alteraNome: setNome, alteraCpf: setCpf, alteraDtNasc: setDtNasc }}>
            {children}
        </UsuarioLogadoContext>
    );
}