import { AppBar, Avatar, Container, Toolbar, Typography } from '@mui/material';
import React, { useEffect, useState } from 'react';
import { api } from '../services/Api';

interface IHeaderPrincipal {
    children: React.ReactNode;
}

interface FormDataType {
    foto: string;
    nome: string;
}
export const HeaderPrincipal: React.FC<IHeaderPrincipal> = ({ children }) => {
    const [cliente, setCliente] = useState<FormDataType>({ foto: 'https://i.pravatar.cc/150?img=11', nome: 'teste' });
    const clientId = localStorage.getItem('client_id_data');

    // Efeito para buscar os dados iniciais do formulário
    useEffect(() => {
        const fetchData = async () => {
            const response = await api.get('/cliente');
            setCliente(response.data)

        };

        fetchData();
    }, [clientId]);
    return (
        <div>
            <AppBar position="relative" color="primary">

                <Toolbar sx={{ p: 1 }}>
                    <Avatar
                        alt={'teste'}
                        src={`data:image/jpeg;base64,${cliente.foto}`}
                        style={{ width: '10vh', height: '10vh' }}
                    />
                    <Typography
                        variant="h6"
                        sx={{ color: 'white', fontWeight: 'bold', marginLeft: 2 }}
                    >
                        {cliente.nome}
                    </Typography>

                </Toolbar>
            </AppBar>

            <Container component="main" sx={{ pt: 4 }}>
                {children}
            </Container>
            <AppBar position="relative" color="primary" sx={{ mt: 5 }}>

                <Toolbar sx={{ p: 1, }}>
                    <img
                        alt={'teste'}
                        src={'https://www.tecsof.com.br/assets/logo.png'}
                        style={{ width: '15vh' }}
                    />
                    <Typography
                        variant="h6"
                        sx={{ color: 'white', fontWeight: 'bold', marginLeft: 2 }}
                    />


                </Toolbar>
            </AppBar>
        </div>
    );
}