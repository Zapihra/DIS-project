import {api, currentUser} from "../api";
import TopBar from "./TopBar";
import PictureRow from "./PictureRow";
import { useState, useEffect, useRef } from "react";
import { Navigate, useParams } from "react-router-dom";


const SearchPage = () => {
    const user = currentUser();
    const {title} = useParams();
    const [pic, setPic] = useState([]);
    const [loading, setLoading] = useState(true);
    const effectDone = useRef(false)

    

    useEffect(() => {

        if (effectDone.current === false){
            
            const pictures = [];
            const revied = [];

            api.pictures(title,"").then(items => {

                items.forEach(pic => {
                    if (!pic["is_private"]) {
                        revied.push(pic["picture_id"])
                    } 
                    
                });
                
                for (let i = 0; i < revied.length; i = i + 4) {
                    pictures.push([revied[i], revied[i+1], revied[i+2], revied[i+3]])           
                }

                setPic(pictures)
                
            });
            
            setLoading(false);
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

export default SearchPage;