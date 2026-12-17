//home page -> can see pictures and click them -> takes to watcherPicture
//in admin -> can take to admin view
import TopBar from "./TopBar";
import PictureRow from "./PictureRow";
import { Navigate,useNavigate } from "react-router-dom";
import { useState, useEffect, useRef } from "react";

import {api, currentUser} from "../api";

const HomePage = () => {
    const user = currentUser();
    const [pic, setPic] = useState([]);
    const [loading, setLoading] = useState(true);
    const effectDone = useRef(false)
    //const navigate = useNavigate();

    useEffect(() => {

        if (effectDone.current === false){
            const pictures = [];
            api.getHome().then( items => {
            for (let i = 0; i < 20; i = i + 4) {
                pictures.push([items[i], items[i+1], items[i+2], items[i+3]])           
            }
            setPic(pictures);
            setLoading(false);
            })
            effectDone.current = true;
        }
        
    }, []);

    if (!user) return <Navigate to="/login"/>
    if (loading) return <div>Loading</div>

    return(
        <div>
            <TopBar/>
                
            {pic.map((index)=>(<PictureRow row={index}/>))}


        </div>
    )
}

export default HomePage;