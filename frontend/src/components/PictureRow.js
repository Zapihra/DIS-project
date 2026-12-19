//handles the adding of pictures to homepage and searchpage
import {Col, Container, Row} from 'react-bootstrap';
import {Link} from 'react-router-dom';
import './css/pictureRow.css';

const PictureRow = ({row}) => {
    
    return(
        <Container>
            <Row>
                {row.map((img, index)=> (//setting picture and link to the picture in a table
                <Col xs={12} md={3}>
                    {img ? (
                    <Link to={`/watcher/${img}`}>
                        <img className='home' src={`http://localhost:8000/picture/${img}`} width={250} height={200}></img>
                    </Link>) : (<div></div>)}
                </Col>

                ))}
            </Row>

        </Container>
    );
}

export default PictureRow;