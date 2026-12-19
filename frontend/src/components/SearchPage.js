//user directed for searched title
//if no title is given the person is directed to homepage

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

        //only loading the page once
        if (effectDone.current === false){
            
            const pictures = [];
            const revied = [];
            //searching for the title
            api.pictures(title,"").then(items => {
                
                //checking if picture is private if not added to a list
                items.forEach(pic => {
                    if (!pic["is_private"]) {
                        revied.push(pic["picture_id"])
                    } 
                    
                });

                //list prepped for use in picture row that takes picture_ids in groups of four
                for (let i = 0; i < revied.length; i = i + 4) {
                    pictures.push([revied[i], revied[i+1], revied[i+2], revied[i+3]])           
                }

                setPic(pictures)
                
            }).catch((e)=> setError(e.message));
            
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