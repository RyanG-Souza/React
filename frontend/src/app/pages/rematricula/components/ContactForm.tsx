// src/components/components/ContactForm.tsx

import { Box, TextField, Typography } from '@mui/material';
import Grid from '@mui/material/Grid';
import { ChangeEvent, forwardRef, useEffect, useImperativeHandle, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { api } from '../../../shared/services/Api';

// Interface para os dados do formulário
interface FormDataType {
    cep?: string;
    logradouro?: string;
    numero?: string;
    bairro?: string;
    complemento?: string;
    cidade?: string;
    estado?: string;
    celular?: string;
    residencial?: string;
    email?: string;
    nomePai?: string;
    cpfPai?: string;
    telefonePai?: string;
    nomeMae?: string;
    cpfMae?: string;
    telefoneMae?: string;
}

// Interface para as funções que o componente vai expor para o pai
export interface FormStepActions {
    handleSave: () => Promise<boolean>;
    ref?: React.Ref<HTMLInputElement>;

}

// O componente agora é envolvido por `forwardRef`
export const ContactForm = forwardRef<FormStepActions>((props, ref) => {

    const location = useLocation();
    const [formData, setFormData] = useState<FormDataType>({});
    const [erro, setError] = useState('');

    // Efeito para buscar os dados iniciais do formulário
    useEffect(() => {
        const fetchData = async () => {
            try {
                const response = await api.post('/contato', {
                    cpf: location.state.cpf,
                    data: location.state.dataNascimento,
                });
                setFormData(response.data);
            } catch (err: any) {
                let mensagemErro = 'Ocorreu um erro desconhecido ao carregar os dados.';
                if (err.response) {
                    mensagemErro = err.response.data.erro || `Erro do servidor: Status ${err.response.status}`;
                } else if (err.request) {
                    mensagemErro = 'Não foi possível conectar ao servidor. Verifique sua conexão.';
                } else {
                    mensagemErro = err.message;
                }
                setError(mensagemErro);
            }
        };

        if (location.state?.cpf && location.state?.dataNascimento) {
            fetchData();
        }
    }, [location.state]);

    // Manipulador de mudança genérico para os campos do formulário
    const handleChange = (e: ChangeEvent<HTMLInputElement>) => {
        const { name, value } = e.target;
        setFormData((prevData) => ({
            ...prevData,
            [name]: value,
        }));
    };
    function sleep(ms: number): Promise<void> {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
    // Função que será exposta e chamada pelo componente pai
    const handleSave = async (): Promise<boolean> => {
        await sleep(1);
        console.log('Salvando dados da etapa de contato:', formData);
        setError(''); // Limpa erros anteriores

        // Aqui você pode adicionar validações antes de enviar
        if (!formData.bairro || !formData.numero) {
            setError('Por favor, preencha todos os campos obrigatórios.');
            return false;
        }

        try {
            // **AQUI É ONDE A MÁGICA ACONTECE**
            // Você faz a chamada PUT/POST para a sua API para salvar os dados desta etapa.
            console.log(location.state);
            await api.put('/atualizar_contato', { formulario: formData, cpf: location.state.cpf, data: location.state.dataNascimento });

            console.log('Dados enviados para a API com sucesso (simulação).');
            return true; // Retorna true em caso de sucesso
        } catch (err: any) {
            let mensagemErro = 'Ocorreu um erro desconhecido ao carregar os dados.';
            if (err.response) {
                mensagemErro = err.response.data.erro || `Erro do servidor: Status ${err.response.status}`;
            } else if (err.request) {
                mensagemErro = 'Não foi possível conectar ao servidor. Verifique sua conexão.';
            } else {
                mensagemErro = err.message;
            }
            setError(mensagemErro);
            return false; // Retorna false em caso de falha 
        }
    };

    // O hook `useImperativeHandle` expõe a função `handleSave` para o pai através da ref
    useImperativeHandle(ref, () => ({
        handleSave,
    }));

    // O JSX do formulário permanece o mesmo
    return (
        <Box component="form" noValidate>
            {erro && <Typography color="error" align="center" sx={{ mb: 2 }}>{erro}</Typography>}

            {/* 1. Contatos */}
            <Typography variant="h6" gutterBottom sx={{ mt: 2, borderBottom: '1px solid #ddd', pb: 1 }}>
                1. Contatos
            </Typography>
            <Grid container spacing={2}>
                <Grid size={{ xs: 12, sm: 4 }}>
                    <TextField fullWidth required name="celular" label="Telefone Celular" value={formData.celular || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.celular }} />
                </Grid>
                <Grid size={{ xs: 12, sm: 4 }}>
                    <TextField fullWidth required name="residencial" label="Telefone Residencial" value={formData.residencial || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.residencial }} />
                </Grid>
                <Grid size={{ xs: 12, sm: 4 }}>
                    <TextField fullWidth name="email" label="E-mail (Opcional)" type="email" value={formData.email || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.email }} />
                </Grid>
            </Grid>

            {/* 2. Endereço do Aluno */}
            <Typography variant="h6" gutterBottom sx={{ mt: 4, borderBottom: '1px solid #ddd', pb: 1 }}>
                2. Endereço do Aluno
            </Typography>
            <Grid container spacing={2}>
                <Grid size={{ xs: 12, sm: 8 }}><TextField fullWidth required name="logradouro" label="Logradouro" value={formData.logradouro || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.logradouro }} /></Grid>
                <Grid size={{ xs: 12, sm: 4 }}><TextField fullWidth required name="numero" label="Número" value={formData.numero || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.numero }} /></Grid>
                <Grid size={{ xs: 12, sm: 6 }}><TextField fullWidth name="complemento" label="Complemento" value={formData.complemento || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.complemento }} /></Grid>
                <Grid size={{ xs: 12, sm: 6 }}><TextField fullWidth required name="bairro" label="Bairro" value={formData.bairro || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.bairro }} /></Grid>
                <Grid size={{ xs: 12, sm: 4 }}><TextField fullWidth required name="cep" label="CEP" value={formData.cep || ''} onChange={handleChange} placeholder="99999-999" InputLabelProps={{ shrink: !!formData.cep }} /></Grid>
                <Grid size={{ xs: 12, sm: 4 }}><TextField fullWidth required name="cidade" label="Cidade" value={formData.cidade || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.cidade }} /></Grid>
                <Grid size={{ xs: 12, sm: 4 }}><TextField fullWidth required name="estado" label="Estado" value={formData.estado || ''} onChange={handleChange} placeholder="Ex: SP" InputLabelProps={{ shrink: !!formData.estado }} /></Grid>
            </Grid>

            {/* 3. Dados dos Pais / Responsáveis */}
            <Typography variant="h6" gutterBottom sx={{ mt: 4, borderBottom: '1px solid #ddd', pb: 1 }}>
                3. Dados dos Pais / Responsáveis
            </Typography>
            <Typography variant="subtitle1" gutterBottom sx={{ mt: 2 }}>Pai</Typography>
            <Grid container spacing={2}>
                <Grid size={{ xs: 12, sm: 6 }}><TextField fullWidth required name="nomePai" label="Nome do Pai" value={formData.nomePai || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.nomePai }} /></Grid>
                <Grid size={{ xs: 12, sm: 3 }}><TextField fullWidth required name="cpfPai" label="CPF do Pai" value={formData.cpfPai || ''} onChange={handleChange} placeholder="999.999.999-99" InputLabelProps={{ shrink: !!formData.cpfPai }} /></Grid>
                <Grid size={{ xs: 12, sm: 3 }}><TextField fullWidth required name="telefonePai" label="Telefone do Pai" value={formData.telefonePai || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.telefonePai }} /></Grid>
            </Grid>
            <Typography variant="subtitle1" gutterBottom sx={{ mt: 2 }}>Mãe</Typography>
            <Grid container spacing={2}>
                <Grid size={{ xs: 12, sm: 6 }}><TextField fullWidth required name="nomeMae" label="Nome da Mãe" value={formData.nomeMae || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.nomeMae }} /></Grid>
                <Grid size={{ xs: 12, sm: 3 }}><TextField fullWidth required name="cpfMae" label="CPF da Mãe" value={formData.cpfMae || ''} onChange={handleChange} placeholder="999.999.999-99" InputLabelProps={{ shrink: !!formData.cpfMae }} /></Grid>
                <Grid size={{ xs: 12, sm: 3 }}><TextField fullWidth required name="telefoneMae" label="Telefone da Mãe" value={formData.telefoneMae || ''} onChange={handleChange} InputLabelProps={{ shrink: !!formData.telefoneMae }} /></Grid>
            </Grid>
        </Box>
    );
});
ContactForm.displayName = 'ContactForm';





