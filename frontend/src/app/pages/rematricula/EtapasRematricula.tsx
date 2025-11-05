// src/components/EtapasRematricula.tsx

import { Box, Button, CircularProgress, Container, Divider, Paper, Step, StepLabel, Stepper, Typography } from '@mui/material';
import React, { useEffect, useRef, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { STEPS } from '../../shared/types';
import { ContactForm, FormStepActions } from './components/ContactForm';
import { EscolaForm } from './components/EscolaForm';
import { MatriculaHeader } from './components/MatriculaHeader';
import { QseForm } from './components/QseForm';

// Componente intermediário para renderizar o formulário da etapa correta
interface StepContentProps {
    step: number;
    formRef: React.Ref<FormStepActions>;
}
const StepContent: React.FC<StepContentProps> = ({ step, formRef }) => {
    switch (step) {
        case 0:
            // Passa a ref recebida para o componente de formulário
            return <ContactForm ref={formRef} />;
        case 1:
            // Nota: O futuro formulário desta etapa também precisará implementar
            // a mesma lógica com `forwardRef` e `useImperativeHandle`.
            return <QseForm ref={formRef} />;
        case 2:
            // Nota: O futuro formulário desta etapa também precisará implementar
            // a mesma lógica com `forwardRef` e `useImperativeHandle`.
            return (<EscolaForm ref={formRef} />)
                ;
        default:
            return <Typography>Etapa Desconhecida</Typography>;
    }
};

export const EtapasRematricula: React.FC = () => {
    const [activeStep, setActiveStep] = useState<number>(0);
    const [completedSteps, setCompletedSteps] = useState<number[]>([]);
    const [isSaving, setIsSaving] = useState<boolean>(false); // Estado para feedback de loading

    // Cria a ref que se conectará à instância do componente de formulário filho
    const formRef = useRef<FormStepActions>(null);

    const location = useLocation();
    const navigate = useNavigate();
    const alunoHeader = location.state?.data; // Usar optional chaining para segurança

    useEffect(() => {
        if (!alunoHeader) {
            console.log('Dados do aluno ausentes, redirecionando para /login');
            navigate('/login', { replace: true });
        }
    }, [alunoHeader, navigate]);

    const isLastStep = activeStep === STEPS.length - 1;

    const handleNext = async () => {
        // Verifica se a ref está anexada e se o componente filho expôs a função
        if (formRef.current?.handleSave) {
            setIsSaving(true);
            const isStepSaved = await formRef.current.handleSave(); // Chama a função do filho
            setIsSaving(false);

            // Se a função de salvar do filho retornar `false` (devido a erro ou validação),
            // a navegação para a próxima etapa é interrompida.
            if (!isStepSaved) {
                return;
            }
        }

        // Se o salvamento foi bem-sucedido (ou se não havia função de salvar), avança a etapa
        const newCompletedSteps = [...completedSteps];
        if (!newCompletedSteps.includes(activeStep)) {
            newCompletedSteps.push(activeStep);
            setCompletedSteps(newCompletedSteps);
        }
        setActiveStep((prevActiveStep) => prevActiveStep + 1);
    };

    const handleBack = () => {
        setActiveStep((prevActiveStep) => prevActiveStep - 1);
    };


    const isStepCompleted = (step: number) => completedSteps.includes(step);

    return (
        <Container component="main" maxWidth="md" sx={{ mb: 4 }}>
            <Typography variant="h4" gutterBottom align="center" sx={{ fontWeight: '300', mb: 4 }}>
                Processo de Rematrícula
            </Typography>

            <MatriculaHeader data={alunoHeader} />

            <Paper elevation={3} sx={{ p: 3, mb: 4 }}>
                <Stepper activeStep={activeStep} alternativeLabel>
                    {STEPS.map((label, index) => (
                        <Step key={label} completed={isStepCompleted(index)}>
                            <StepLabel>{label}</StepLabel>
                        </Step>
                    ))}
                </Stepper>
            </Paper>

            <Paper elevation={3} sx={{ p: 4 }}>
                {activeStep >= STEPS.length ? (
                    <Box sx={{ textAlign: 'center', py: 6 }}>
                        <Typography variant="h5" color="success.main" gutterBottom>
                            Parabéns! Todas as etapas foram concluídas.
                        </Typography>
                        {/* <Button
                            variant="contained"
                            color="success"
                            sx={{ mt: 3, p: 1.5, fontSize: '1.1rem' }}
                        >
                            Finalizar Rematrícula
                        </Button> */}
                    </Box>
                ) : (
                    <Box sx={{ py: 2 }}>
                        <Typography variant="h6" gutterBottom>
                            Etapa {activeStep + 1}: {STEPS[activeStep]}
                        </Typography>
                        <Divider sx={{ mb: 3 }} />

                        {/* Renderiza o conteúdo da etapa passando a ref */}
                        <StepContent step={activeStep} formRef={formRef} />

                        <Box sx={{ display: 'flex', flexDirection: 'row', pt: 4 }}>
                            <Button
                                color="inherit"
                                disabled={activeStep === 0 || isSaving}
                                onClick={handleBack}
                                sx={{ mr: 1 }}
                            >
                                Voltar
                            </Button>
                            <Box sx={{ flex: '1 1 auto' }} />
                            <Button
                                onClick={handleNext}
                                variant="contained"
                                color="primary"
                                disabled={isSaving}
                            >
                                {isSaving ? <CircularProgress size={24} color="inherit" /> : (isLastStep ? 'Revisar e Concluir' : 'Próxima Etapa')}
                            </Button>
                        </Box>
                    </Box>
                )}
            </Paper>
        </Container>
    );
};