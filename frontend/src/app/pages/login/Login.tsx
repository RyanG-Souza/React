import { Box, Button, Container, Paper, TextField, Typography, } from '@mui/material';
import React, { useEffect, useState } from 'react';

// Importa os ícones
import DomainIcon from '@mui/icons-material/Domain';
import LoginIcon from '@mui/icons-material/Login';
import 'dayjs/locale/pt-br'; // ⬅️ IMPORTANTE: Importa o locale
import { useNavigate, useParams } from 'react-router-dom';

import { DatePicker, LocalizationProvider } from '@mui/x-date-pickers';
import { AdapterDayjs } from '@mui/x-date-pickers/AdapterDayjs';

import { Dayjs } from 'dayjs';
import { api } from '../../shared/services/Api';
import { CpfHelper } from '../../shared/utils/CpfHelper';


// Não se esqueça de ligar a função ao formulário:
// <form onSubmit={handleSubmit}>
export const Login = () => {
  // Define os states com tipagem explícita para string
  const [cpf, setCpf] = useState<string>('');
  const [dataNascimento, setDataNascimento] = useState<Dayjs | null>();
  const [erro, setError] = useState('');
  const parametros = useParams();
  const EXPIRATION_TIME_MS = 1 * 60 * 1000;
  useEffect(() => {
    const clientName = parametros.cliente;
    const valueToStore = clientName!.toLowerCase();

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
  }, [parametros]);
  // Define a tipagem do evento de mudança para elementos de input
  const handleCpfChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const valorInput = event.target.value;

    // 1. Remove tudo que não for dígito
    const digitos = valorInput.replace(/\D/g, '');

    // 2. Limita a 11 dígitos para evitar overflow
    const cpfLimpo = digitos.substring(0, 11);

    // 3. Atualiza o estado APENAS com os dígitos limpos
    setCpf(cpfLimpo);

  };

  // Define a tipagem do evento de mudança para elementos de input
  // A função recebe o novo valor (newValue) diretamente
  const handleDataNascimentoChange = (newValue: Dayjs | null) => {
    // 1. O 'newValue' JÁ É o objeto de data (Dayjs)
    setDataNascimento(newValue);

  };
  const navigate = useNavigate();
  // Define a tipagem do evento de submissão do formulário

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    try {
      // Axios envia o objeto JavaScript como JSON automaticamente
      // e lança um erro para status de falha (4xx, 5xx).
      if (dataNascimento && cpf) {
        // 2. USA O MÉTODO .format() DO DAYJS
        // O argumento 'DD/MM/YYYY' define o formato que a sua API espera.
        const dataNascimentoParaAPI = dataNascimento.format('DD/MM/YYYY');
        console.log(dataNascimentoParaAPI);
        const response = await api.get('/verificar', { params: { 'cpf': cpf, 'data': dataNascimentoParaAPI } });


        // 1. Verifica se o estado de dataNascimento não é nulo

        console.log('Rematrícula enviada com sucesso! Protocolo:', response);

        const dadosParaNavegacao = {
          data: response.data,
          cpf: cpf,
          dataNascimento: dataNascimentoParaAPI
        };

        navigate('/rematricula', { state: dadosParaNavegacao });
      }
    } catch (err: any) {
      console.log('entrou erro', err);

      let mensagemErro = 'Ocorreu um erro desconhecido.';

      if (err.response) {
        // Erro retornado pelo servidor (Status 4xx ou 5xx)
        // Tenta usar a mensagem de erro do corpo da resposta (data)
        mensagemErro = err.response.data.erro || `Erro do servidor: Status ${err.response.status}`;
      } else if (err.request) {
        // A requisição foi feita mas não houve resposta (ex: erro de rede)
        mensagemErro = 'Não foi possível conectar ao servidor. Verifique sua conexão.';
      } else {
        // Algo aconteceu na configuração da requisição que disparou um erro
        mensagemErro = err.message;
      }

      setError(mensagemErro);

    }
  };
  return (
    <Container component="main" maxWidth="xs" sx={{ mt: 8 }}>
      <Paper elevation={3} sx={{ p: 4, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>

        {/* Ícone da Escola/Prédio */}
        <DomainIcon
          sx={{
            fontSize: 60,
            color: 'primary.main', // Azul padrão do MUI
            mb: 1,
          }}
        />

        {/* Título Principal */}
        <Typography component="h1" variant="h5" color="primary" sx={{ fontWeight: 'bold', mb: 1 }}>
          Renovação de Matrícula
        </Typography>

        {/* Instrução */}
        <Typography variant="body2" align="center" sx={{ mb: 3 }}>
          Confirme a renovação do aluno informando os dados abaixo:
        </Typography>

        {/* Formulário */}
        {/* O 'component="form"' garante que o Box se comporta como um <form> */}
        <Box component="form" onSubmit={handleSubmit} sx={{ width: '100%' }}>

          {/* Campo CPF do Aluno */}
          <Typography variant="subtitle2" sx={{ fontWeight: 'medium', mt: 2, mb: 0.5 }}>
            CPF do Aluno
          </Typography>
          <TextField
            margin="none"
            fullWidth
            id="cpf"
            placeholder="000.000.000-00"
            name="cpf"
            autoComplete="off"
            value={CpfHelper(cpf)}

            onChange={handleCpfChange}
          />

          {/* Campo Data de Nascimento do Aluno */}
          <Typography variant="subtitle2" sx={{ fontWeight: 'medium', mt: 2, mb: 0.5 }}>
            Data de Nascimento do Aluno
          </Typography>


          <LocalizationProvider dateAdapter={AdapterDayjs} adapterLocale='pt-br'>
            <DatePicker
              value={dataNascimento} // 'dataNascimento' deve ser um objeto Dayjs
              onChange={handleDataNascimentoChange}
              slotProps={{
                textField: { fullWidth: true } // Para que o TextField interno ocupe todo o espaço
              }}
            />
          </LocalizationProvider>


          {/* Botão de Acesso */}
          <Button
            type="submit"
            fullWidth
            variant="contained"
            endIcon={<LoginIcon />}
            sx={{ mt: 3, mb: 2, p: 1.5, fontSize: '1rem', fontWeight: 'bold' }}
          >
            Confirmar Acesso

          </Button>
        </Box>
        {erro && <p style={{ color: 'red' }}>Erro: {erro}</p>}

        {/* Aviso Legal */}
        <Typography variant="caption" align="center" sx={{ color: 'text.secondary', mt: 1 }}>
          As informações fornecidas são utilizadas apenas para verificação da matrícula.
        </Typography>
      </Paper>
    </Container>
  );
};

