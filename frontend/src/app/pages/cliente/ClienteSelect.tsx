// Ex: src/components/ClientSelect.js

import VpnKeyIcon from '@mui/icons-material/VpnKey';
import {
    Box,
    Button,
    Container,
    Paper,
    TextField,
    Typography
} from '@mui/material';
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

// Nota: Ajustei o tempo para 1 minuto (1 * 60 * 1000) baseado no seu código, 
// mas lembre-se que 1 hora seriam (60 * 60 * 1000)
const EXPIRATION_TIME_MS = 1 * 60 * 1000;

export const ClientSelect = () => {
    const [clientName, setClientName] = useState('');
    const navigate = useNavigate();

    const handleSelect = () => {
        // Validação simples para garantir que o campo não está vazio
        if (!clientName.trim()) {
            // Poderia adicionar um state para mostrar um erro visual
            alert("Por favor, digite o código do cliente.");
            return;
        }

        const valueToStore = clientName.toLowerCase();

        // 1. Calcula o timestamp de expiração
        const now = new Date().getTime();
        const expirationTime = now + EXPIRATION_TIME_MS;

        // 2. Cria o objeto
        const dataToStore = {
            value: valueToStore,
            expiry: expirationTime,
        };

        // 3. Armazena no Local Storage
        localStorage.setItem('client_id_data', JSON.stringify(dataToStore));

        navigate('/login');
    };

    console.log('entrou');

    return (
        // Container: Centraliza o conteúdo e limita a largura máxima.
        <Container component="main" maxWidth="xs">
            {/* Box: Oferece recursos de layout como flexbox e espaçamento (com a prop `sx`). */}
            <Box
                sx={{
                    marginTop: 8, // Espaçamento superior
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                }}
            >
                {/* Paper: Adiciona um fundo elevado com sombra sutil para destacar a área. */}
                <Paper
                    elevation={3}
                    sx={{
                        padding: 4,
                        width: '100%',
                        textAlign: 'center'
                    }}
                >
                    {/* Ícone e Título */}
                    <VpnKeyIcon color="primary" sx={{ fontSize: 40, mb: 1 }} />
                    <Typography component="h1" variant="h5" gutterBottom>
                        Seleção de Cliente
                    </Typography>

                    <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
                        Digite o código único para acessar.
                    </Typography>

                    {/* Campo de Entrada (TextField) */}
                    <TextField
                        margin="normal" // Espaçamento padrão para o campo
                        required
                        fullWidth // Ocupa a largura total do Paper
                        id="client-code"
                        label="Código do Cliente"
                        name="clientName"
                        autoFocus
                        value={clientName}
                        onChange={(e) => setClientName(e.target.value)}
                        placeholder="ex: pmposse"
                    />

                    {/* Botão (Button) */}
                    <Button
                        type="submit"
                        fullWidth
                        variant="contained" // Botão preenchido (destaque)
                        color="primary"
                        onClick={handleSelect}
                        sx={{ mt: 3, mb: 2 }} // Espaçamento superior e inferior
                    >
                        Selecionar e Continuar
                    </Button>
                </Paper>
            </Box>
        </Container>
    );
}