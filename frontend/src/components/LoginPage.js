// just redirection to either admin account or watcher accout

import { useNavigate } from "react-router-dom";

//Roles for demo (admin, watcher, restricted watcher)
const USER_OPTIONS = [
    {user_id: 1, display_name:"admin_anna", role: "admin"},
    {user_id: 18, display_name:"silly_beagle34", role: "watcher"},
    {user_id: 25, display_name:"cozy_kitten49", role: "watcher"},
];
const LoginPage = () => {
    const navigate = useNavigate();

    // save vhosen user and go to their starting page
    const choose = (user) => {
        localStorage.setItem("user", JSON.stringify(user));
        navigate(user.role === "admin" ? "/admin" : "/home");
    };
    return(
        <>
        <div>
            <h1 style={{ color: 'black !important' }}>PetStagram</h1>
            <p>Continue as:</p>
            {USER_OPTIONS.map((u)=>(
                <button key={u.user_id} onClick={() => choose(u)} style={{ display: "block", margin: "8px 0"}}>
                    {u.role}:{u.display_name}
                </button>
            ))}
        </div>
        </>
    )
}

export default LoginPage;
