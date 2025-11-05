// src/components/components/ContactForm.tsx

import { Box, FormControlLabel, FormGroup, Radio, RadioGroup, Switch, TextField, Typography } from '@mui/material';
import Grid from '@mui/material/Grid';
import { forwardRef, useEffect, useImperativeHandle, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { api } from '../../../shared/services/Api';



interface IFormData {
    qsePonto?: { referencial: number; nome: string; valor_selecionado: number; }[];
    // qseGrau agora é um objeto único ou undefined
    qseGrau?: { referencial: number; nome?: string; selecionado: boolean; }[];
    qseServidor?: { referencial: number; nome: string; checked: boolean; }[];
}

// Interface para as funções que o componente vai expor para o pai
export interface FormStepActions {
    handleSave: () => Promise<boolean>;
    ref?: React.Ref<HTMLInputElement>;

}

// O componente agora é envolvido por `forwardRef`
export const QseForm = forwardRef<FormStepActions>((props, ref) => {
    const location = useLocation();
    const [formData, setFormData] = useState<IFormData>({});
    const [erro, setError] = useState('');


    // Efeito para buscar os dados iniciais do formulário
    useEffect(() => {
        const fetchData = async () => {
            try {

                const response = await api.post('/qse', {
                    cpf: location.state.cpf,
                    data: location.state.dataNascimento,
                });
                console.log(response.data);
                setFormData(response.data)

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

    // Use este bloco para monitorar as mudanças em 'formData'
    useEffect(() => {
        // Este console.log só rodará DEPOIS que formData for atualizado e o componente for re-renderizado
        console.log("formData atualizado:", formData);
        // Você verá o objeto completo aqui:
        // { "qse_ponto": [ ... ], "qse_grau": [ ... ], "qse_servidor": [ ... ] }
    }, [formData]); // O array de dependências garante que isso rode semp
    // re que formData mudar
    // Manipulador de mudança genérico para os campos do formulário
    // Assumindo que você quer atualizar o 'referencial' com o valor do TextField

    const handleChangeArray = (
        arrayKey: keyof IFormData,
        index: number,
        newValue: number | boolean, // Valor do input (true/false para 'selecionado')
        propertyToUpdate: 'valor_selecionado' | 'checked' | 'selecionado' // Propriedade dentro do objeto
    ) => {
        // 1. Obtém a cópia do array atual (ou um array vazio se for undefined)
        const currentArray = formData[arrayKey] || [];

        // 2. Cria um novo array mapeando o original
        const updatedArray = currentArray.map((item, i) => {

            // Comportamento original (para checkboxes, inputs de valor, etc.)
            if (i === index) {
                // 4. Retorna um novo objeto com a propriedade atualizada
                return {
                    ...item,
                    [propertyToUpdate]: newValue
                };
            }
            // Se a propriedade a ser atualizada for 'selecionado' e for o array de radio
            if (propertyToUpdate === 'selecionado') {
                // B. Para *todos os outros itens* (e o item clicado se newValue for false), 
                // define 'selecionado: false'
                return {
                    ...item,
                    [propertyToUpdate]: false
                };
            }
            // ---------------------------------------------------
            // 5. Retorna o item original se não for o índice a ser alterado e não for um radio button
            return item;
        });

        // 6. Atualiza o estado do formulário
        setFormData({
            ...formData,
            [arrayKey]: updatedArray,
        });
    };

    // const handleRadioChange = (e: ChangeEvent<HTMLInputElement>) => {
    //     const { value } = e.target;
    //     console.log(value);

    //     const updatedArray = {
    //         referencial: Number(value),
    //         selecionado: true
    //     };


    //     setFormData({
    //         ...formData,
    //         ['qseGrau']: updatedArray,
    //     });
    // };
    function sleep(ms: number): Promise<void> {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
    // Função que será exposta e chamada pelo componente pai
    const handleSave = async (): Promise<boolean> => {
        await sleep(1);
        console.log('Salvando dados da etapa de contato:', formData);
        setError(''); // Limpa erros anteriores

        // Aqui você pode adicionar validações antes de enviar
        if (!formData.qsePonto || !formData.qseGrau) {
            setError('Por favor, preencha todos os campos obrigatórios.');
            return false;
        }

        try {
            // **AQUI É ONDE A MÁGICA ACONTECE**
            // Você faz a chamada PUT/POST para a sua API para salvar os dados desta etapa.
            // const api = axios.create({ baseURL: 'http://localhost:5000' });
            // await api.put('/atualizar-contato/', { formulario: formData, cpf: location.state.cpf });

            await api.put('/atualizar_qse', { formulario: formData, cpf: location.state.cpf, data: location.state.dataNascimento });

            console.log('Dados enviados para a API com sucesso (simulação).');
            return true; // Retorna true em caso de sucesso
        } catch (err: any) {
            console.error("Erro ao salvar dados:", err);
            setError('Não foi possível salvar os dados. Verifique os campos e tente novamente.');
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
                1. Variaveis
            </Typography>
            <Grid container spacing={2}>


                {formData.qsePonto && formData.qsePonto.map((element, index) => (
                    <Grid size={{ xs: 12, sm: 4 }} key={element.referencial}>

                        <TextField
                            fullWidth
                            required
                            // 🎯 O SEGREDDO: Use type="number"
                            type="number"
                            name={String(element.referencial)}
                            label={element.nome}
                            onChange={(e) => handleChangeArray('qsePonto', index, Number(e.target.value), 'valor_selecionado')}
                            defaultValue={element.valor_selecionado}
                            // Opcional: Adicionar props ao input nativo
                            InputProps={{
                                inputProps: {
                                    min: 0, // Exemplo: Valor mínimo 0
                                    max: 4,
                                    step: 1 // Exemplo: Passo de 1 em 1
                                }
                            }}
                        />
                    </Grid>
                ))}
            </Grid>
            <Typography variant="h6" gutterBottom sx={{ mt: 2, borderBottom: '1px solid #ddd', pb: 1 }}>
                2. Grau de Instrução do chefe da familia
            </Typography>
            <Grid container spacing={2}>

                <FormGroup>
                    <RadioGroup
                        aria-labelledby="demo-controlled-radio-buttons-group"
                        name="controlled-radio-buttons-group"
                    // onChange={handleChangeArray}

                    >

                        {formData.qseGrau && formData.qseGrau.map((element, index) => (
                            <FormControlLabel
                                key={element.referencial}
                                value={element.referencial}
                                checked={!!element.selecionado}
                                control={<Radio
                                    onChange={(e) => {
                                        const novoValor = e.target.checked;
                                        console.log(novoValor);
                                        // 2. Chama a função de atualização.
                                        // A função já está correta, usando 'checked' como propertyToUpdate.
                                        handleChangeArray('qseGrau', index, novoValor, 'selecionado');
                                    }} />}
                                label={element.nome}
                            />

                        ))}

                    </RadioGroup>
                </FormGroup>

            </Grid>
            <Typography variant="h6" gutterBottom sx={{ mt: 2, borderBottom: '1px solid #ddd', pb: 1 }}>
                3. Acesso a Serviçoes Públicos
            </Typography>
            <Grid container spacing={2}>


                {formData.qseServidor && formData.qseServidor.map((element, index) => (
                    <Grid size={{ xs: 12, sm: 4 }} key={element.referencial}>
                        <FormControlLabel
                            control={
                                <Switch
                                    // 1. Mapeia o valor (0 ou 1) para o estado booleano 'checked'

                                    checked={!!element.checked}
                                    name={String(element.referencial)}
                                    key={element.referencial}
                                    onChange={(e) => {
                                        const novoValor = e.target.checked;
                                        console.log(novoValor);
                                        // 2. Chama a função de atualização.
                                        // A função já está correta, usando 'checked' como propertyToUpdate.
                                        handleChangeArray('qseServidor', index, novoValor, 'checked');
                                    }}
                                />
                            }
                            label={element.nome}
                        />
                    </Grid>
                ))}
            </Grid>
        </Box>
    );
});
QseForm.displayName = 'QseForm';





