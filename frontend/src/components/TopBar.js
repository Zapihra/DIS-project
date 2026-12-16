//Help navigate between pages. Shows who is logged in and based on role shows different options for user

import { Link, useNavigate } from "react-router-dom";
import { currentUser } from "../api";

const TopBar = () =>{
    const navigate =useNavigate();
    const user = currentUser();

    //Froget user and navigate back to login page
    const logout = () =>{
        localStorage.removeItem("user");
        navigate("/login")
    };

    return (
        <div className="topbar">
            <Link to= "/home">home</Link>
            {user?.role === "admin" && <Link to="/admin">Admin</Link>}
            <span className="muted">{user?.display_name} ({user?.role})</span>
            <button onClick={logout}>Switch users</button>
        </div>
    );
};

export default TopBar;