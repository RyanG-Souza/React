import { Avatar, Divider, Grid, Paper, Typography } from '@mui/material';
import React from 'react';
import { AlunoData } from '../../../shared/types';

interface MatriculaHeaderProps {
    data: AlunoData;
}

export const MatriculaHeader: React.FC<MatriculaHeaderProps> = ({ data }) => {
    console.log(data);
    // Se 'data' for nulo ou indefinido, retorna um componente vazio para evitar erros.
    if (!data) {
        return null;
    }

    return (
        <Paper elevation={1} sx={{ p: 2, mb: 4, bgcolor: 'grey.100' }}>
            <Grid container spacing={2} alignItems="center">
                <Grid size={4}>
                    <Avatar alt={data.nome} src={`data:image/jpeg;base64,${data.foto}`} sx={{ width: 64, height: 64 }} />
                </Grid>
                <Grid size={8}>
                    <Typography variant="h6" sx={{ fontWeight: 'bold', color: 'primary.main' }}>
                        {data.nome}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                        {data.escola}
                    </Typography>
                </Grid>
            </Grid>
            <Divider sx={{ my: 1.5 }} />
            <Grid container spacing={2}>
                <Grid size={6}>
                    <Typography variant="caption" color="text.secondary">
                        Turma Atual:
                    </Typography>
                    <Typography variant="body1" sx={{ fontWeight: 'medium' }}>
                        {data.turmaAtual}
                    </Typography>
                </Grid>
                <Grid size={6}>
                    <Typography variant="caption" display="block" color="text.secondary">
                        Turma Seguinte:
                    </Typography>
                    <Typography variant="body1" sx={{ fontWeight: 'medium', color: 'success.main' }}>
                        {data.turmaProx}
                    </Typography>
                </Grid>
            </Grid>
        </Paper>
    );
};