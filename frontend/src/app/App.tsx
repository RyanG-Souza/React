import { Routes } from "./routes";
import { HeaderPrincipal } from "./shared/components";
import { UsuarioLogadoProvider } from "./shared/contexts";


function App() {
  return (
    <UsuarioLogadoProvider>
      <HeaderPrincipal>
        <Routes />
      </HeaderPrincipal>
    </UsuarioLogadoProvider>
  );
}

export default App;
