//has the wanted picture and see and write comments
// picture info (owner, tags, title, views) from postgre
//Image from mongo
import { useEffect,useState, useRef } from "react";
import { Navigate, useParams } from "react-router-dom";
import {Col, Container, Row} from 'react-bootstrap';
import {api, currentUser} from "../api";
import TopBar from "./TopBar";
import Comment from "./Comment";
import './css/watcherPage.css';

const WatcherPage = () => {

    const {picture} = useParams();
    const user = currentUser();
    const[error, setError] = useState("");
    const [info, setInfo] = useState(null);
    const [imageFailed, setImageFailed] = useState(false)
    const [pic, setPic] = useState();
    const effectDone = useRef(false);

    //load picture info when page opens
    useEffect(() =>{

         if (effectDone.current === false){
            if (user) api.picture(picture, user.role).then(setInfo).catch((e)=> setError(e.message));
                effectDone.current = true
            }
    }, [picture]);

    if (!user) return <Navigate to="/login"/>;

    return(
        <div>
        <TopBar/>
            <div className="page">
                <Container>
                <Row>
                <Col>
                    {error && <p className="error">{error}</p>}
                    {info && (
                        <>
                            <h2>
                                {info.title}
                                {info.is_private && <span className="private">(private)</span>}
                            </h2>
                            <img className="watcher" src={`http://localhost:8000/picture/${picture}`}></img>
                            {imageFailed ? <div className="image-placeholder"> No image for {info.picture_id}</div>
                            : <p></p>}

                            <p className="muted"> by {info.owner} · {info.clicks} views</p>
                            <p>{info.tags.map((t)=> <span key={t} className="tag">#{t}</span>)}</p>
                         </>
                    )}
                        </Col>
                        <Col>
                        {info && (
                            <Comment pictureId={info.picture_id} />
                        )}
                            </Col>
                       
                </Row>
                </Container>
            </div>
        
        </div>
    )
}

export default WatcherPage;