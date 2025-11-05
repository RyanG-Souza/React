import { BrowserRouter, Navigate, Route, Routes as Switch } from "react-router-dom";
import { ClientSelect, Dashboard, EtapasRematricula, Lista, Login } from "../pages";


export const Routes = () => {
    return (
        <BrowserRouter>
            <Switch>
                <Route path="/selecionar-cliente" element={<ClientSelect />} />


                <Route path="/pagina-inicial" element={<Dashboard />} />


                <Route path="/login/:cliente" element={<Login />} />

                <Route path="/lista" element={<Lista />} />
                <Route path="/rematricula" element={<EtapasRematricula />} />

                <Route path="*" element={<Navigate to="/login/" />} />

                {/* <Route element={<ClientProtectedRoute />}> */}
                {/* </Route> */}
            </Switch>
        </BrowserRouter>
    );

}