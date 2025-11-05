// src/components/components/ContactForm.tsx

import { FormControl, FormControlLabel, FormLabel, Radio, RadioGroup, Typography } from '@mui/material';
import { ChangeEvent, forwardRef, useImperativeHandle, useState } from 'react';

// Interface para as funções que o componente vai expor para o pai
export interface FormStepActions {
    handleSave: () => Promise<boolean>;
    ref?: React.Ref<HTMLInputElement>;

}

// O componente agora é envolvido por `forwardRef`
export const EscolaForm = forwardRef<FormStepActions>((props, ref) => {
    const [formData, setFormData] = useState<string>();
    const [erro, setError] = useState('');

    const handleRadioChange = (e: ChangeEvent<HTMLInputElement>) => {
        const { value } = e.target;
        setFormData(value);
    };
    // Manipulador de mudança genérico para os campos do formulário

    function sleep(ms: number): Promise<void> {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
    const handleSave = async (): Promise<boolean> => {
        await sleep(1);
        console.log('Salvando dados da etapa de contato:', formData);
        setError(''); // Limpa erros anteriores

        try {
            console.log('Dados enviados para a API com sucesso (simulação).');
            return true; // Retorna true em caso de sucesso
        } catch (err: any) {
            console.error("Erro ao salvar dados:", err);
            setError('Não foi possível salvar os dados. Verifique os campos e tente novamente.');
            return false; // Retorna false em caso de falha 
        }
    };


    useImperativeHandle(ref, () => ({
        handleSave,
    }));

    return (
        <FormControl>
            <FormLabel id="demo-controlled-radio-buttons-group">Deseja manter na mesma instituição de ensino?</FormLabel>

            <RadioGroup
                aria-labelledby="demo-controlled-radio-buttons-group"
                name="controlled-radio-buttons-group"
                onChange={handleRadioChange}
                defaultValue={'yes'}
            >
                <FormControlLabel value="yes" control={<Radio />} label="Sim" />
                <FormControlLabel value="not" control={<Radio />} label="Não" />
                {formData == 'not' && <Typography color="error" align="center" sx={{ mb: 2 }}>{'Favor entrar em contato com a secretaria para realizar a troca!'}</Typography>}
            </RadioGroup>

        </FormControl>
    );
});
EscolaForm.displayName = 'ContactForm';





