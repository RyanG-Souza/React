import { Navigate, Outlet } from 'react-router-dom';

export const ClientProtectedRoute = () => {
    // 1. Pega o clientId
    const clientId = localStorage.getItem('client_id_data');
    // Pega o caminho atual
    const { pathname } = window.location;

    // 2. Se NÃO tiver clientId
    if (!clientId) {
        // Verifica se a rota atual JÁ É a de selecionar cliente
        // Vamos assumir que a rota de selecionar cliente é '/selecionar-cliente'
        const isClientSelectionRoute = pathname === '/selecionar-cliente';

        // Se a rota atual NÃO for a de selecionar cliente, REDIRECIONA
        if (!isClientSelectionRoute) {
            // Redireciona para a rota de seleção de cliente. 
            // O 'replace' evita que o usuário volte para a rota restrita.
            return <Navigate to="/selecionar-cliente" replace />;
        }
    }

    // Deserializa o objeto
    if (clientId) {
        const item = JSON.parse(clientId);
        const now = new Date().getTime(); // Tempo atual
        // Compara o tempo atual com o tempo de expiração
        if (now > item.expiry) {
            // Expirou! Remove o item do localStorage
            localStorage.removeItem('client_id_data');
            console.log("client_id expirou e foi removido.");
        }
    }






    // 3. Se tiver clientId (ou se for a rota de selecionar cliente SEM o clientId),
    // libera o acesso. Se for um layout para rotas filhas, use <Outlet />.
    // Para rotas individuais (como a de seleção de cliente), apenas retorna children ou <Outlet />.

    // Se não houver clientId, mas a rota for a de seleção de cliente, o fluxo segue (retorna Outlet).
    // Se houver clientId, o fluxo segue (retorna Outlet).

    return <Outlet />;
};

