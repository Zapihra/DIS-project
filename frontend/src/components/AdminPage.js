// admin view -> has user search and picture search
// admin can ban and block users
//This page is only for the admin
import { useState, useEffect } from "react";
import { Navigate,useNavigate } from "react-router-dom";
import {api, currentUser} from "../api";
import PictureSearch from "./PictureSearch";

const AdminPage = () => {
    const navigate = useNavigate();
    const user = currentUser();
    const [userQuery, setUserQuery] = useState("");
    const[users, setUsers] = useState([]);
    const[pictures, setPictures] = useState([]);
    const [error, setError] = useState("");

    // When the page opens all users and pictures are loaded 
    useEffect(()=>{
        if(user && user.role === "admin"){
            api.users("").then(setUsers).catch((e)=> setError(e.message))
            api.pictures("","title","admin").then(setPictures).catch((e)=> setError(e.message))
        }
    }, []);

    if (!user) return <Navigate to="/login"/>
    if (user.role !== "admin") return <Navigate to="/home"/>

    // Search users
    const searchUsers = (e) =>{
        e.preventDefault();
        api.users(userQuery).then(setUsers).catch((e)=> setError(e.message));
    };

    //Search pictures
    const searchPictures = (q,by) =>{
        api.pictures(q,by, "admin").then(setPictures).catch((e) => setError(e.message))
    }

    //change can_comment and is_banned status and after backend returns ok then the row in list is updated and shown
    const toggleUser = (u, field, apiCall)=>{
        apiCall(u.user_id, !u[field]).then(()=> setUsers(users.map((x) => x.user_id === u.user_id ? { ...x, [field] : !u[field]}:x))).catch((e)=> setError(e.message));
    };

    //make picture pirvate or public and update that row
    const togglePrivate = (p) =>{
        api.setPrivate(p.picture_id, !p.is_private).then(()=> setPictures(pictures.map((x) => x.picture_id === p.picture_id ? {...x, is_private : !p.is_private}: x))).catch((e)=> setError(e.message));
    };

    const switchUser = () =>{
        localStorage.removeItem("user");
        navigate("/login");
    }

    return(
        <div className="admin-page">
            <div className="admin-header">
                <button className="box-button" onClick={() => navigate("/home")}>Home</button>
                <h2>Admin</h2>
                <span className="spacer"/>
                <button className="box-button" onClick={switchUser} title="Switch user">Profile<br /><span className="muted">{user.display_name}</span>
                </button>
            </div>
            {error && <p className="error">{error}</p>}

            <div className="admin-columns">
                <div className="admin-column">
                    <form className="admin-search" onSubmit={searchUsers}>
                        <input value={userQuery} onChange={(e) => setUserQuery(e.target.value)} placeholder="Search users"/>
                        <button type="submit">Search</button>
                    </form>
                    <ul className="admin-list">
                        {users.map((u)=>(
                            <li key={u.user_id}>
                                <span className="admin-name">
                                    {u.display_name}
                                    {!u.can_comment && <span className="private"> · no comments</span>}
                                    {u.is_banned && <span className="private"> · banned</span>}
                                </span>
                                {u.role !== "admin" && (
                                    <span className="admin-actions">
                                        <button className="link-button" onClick={() => toggleUser(u,"can_comment", api.setCanComment)}>
                                            {u.can_comment ? "Block comments" : "Allow comments"}
                                        </button>
                                        <button className="link-button" onClick={() => toggleUser(u, "is_banned", api.setBanned)}>
                                            {u.is_banned ? "Unban" : "Ban"}
                                        </button>
                                    </span>
                                )}
                            </li>
                        ))}
                        <li>{users.length === 0 && <p className="muted">No users found</p>}</li>
                    </ul>
                </div>
                <div className="admin-column">
                    <div className="admin-search">
                        <PictureSearch onSearch={searchPictures}/>
                    </div>
                    <ul className="admin-list">
                        {pictures.map((p) =>(
                            <li key={p.picture_id}>
                                <span className=" admin-name clickable" onClick={() => navigate (`/watcher/${p.owner}/${p.picture_id}`)}>
                                    {p.title}
                                    {p.is_private && <span className="private"> · private</span>}
                                </span>
                                <button className="link-button" onClick={()=> togglePrivate(p)}>
                                    {p.is_private ? "Make public" : "Make private"}
                                </button>
                            </li>
                        ))}
                        <li>{pictures.length === 0 && <p className="muted">No pictures found</p>}</li>
                    </ul>
                </div>
            </div>
        </div>
    );
};

export default AdminPage;