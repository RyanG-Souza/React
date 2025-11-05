export const CpfHelper = (cpf: string) => {


    if (typeof cpf !== 'string') {
        return ''
    }

    const digitos = cpf.replace(/\D/g, '')

    if (digitos.length !== 11) {
        return cpf;
    }

    const cpfFormatado = digitos.replace(
        /^(\d{3})(\d{3})(\d{3})(\d{2})$/,
        '$1.$2.$3-$4'
    )

    return cpfFormatado
}