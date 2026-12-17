// just redirection to either admin account or watcher accout

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";

//Roles for demo (admin, watcher, restricted watcher)
const USER_OPTIONS = [
    {user_id: 1, label: "admin_anna (admin)"},
    {user_id: 3, label: "furry_paws95 (content maker)"},
    {user_id: 18, label: "silly_beagle34 (Watcher)"},
    {user_id: 25, label: "cozy_kitten49 (watcher, blocked from commenting)"},
    {user_id: 30, label: "brave-goldfish94 (banned)"},
];
const LoginPage = () => {
    const navigate = useNavigate();
    const [error, setError] = useState("");

    // save vhosen user and go to their starting page
    const choose = (userId) => {
        setError("");
        api.userInfo(userId).then((user)=>{
            localStorage.setItem("user", JSON.stringify(user));
            navigate(user.role === "admin" ? "/admin" : "/home");
        }).catch((e) => setError(e.message));
    };
    return(
        <>
        <div className="page">
            <h1>PetStagram</h1>
            <p>Continue as:</p>
            {USER_OPTIONS.map((u)=>(
                <button key={u.user_id} onClick={() => choose(u.user_id)} style={{ display: "block", margin: "8px 0"}}>
                    {u.label}
                </button>
            ))}
            {error && <p className="error">{error}</p>}
        </div>
        </>
    )
}

export default LoginPage;
