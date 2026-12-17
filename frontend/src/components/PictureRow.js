import {Col, Container, Row} from 'react-bootstrap';
import {Link} from 'react-router-dom';
import './css/pictureRow.css';

const PictureRow = ({row}) => {
    console.log(row)

    return(
        <Container>
            <Row>
                <Col xs={12} md={3}>
                    <Link to={`/watcher/${row[0]}`}>
                        <img className='home' src={`http://localhost:8000/picture/${row[0]}`} width={250} height={200}></img>
                    </Link>
                </Col>
                <Col xs={12} md={3}>
                    <Link to={`/watcher/${row[1]}`}>
                        <img className='home' src={`http://localhost:8000/picture/${row[1]}`} width={250} height={200}></img>
                    </Link>
                </Col>
                <Col xs={12} md={3}>
                    <Link to={`/watcher/${row[2]}`}>
                        <img className='home' src={`http://localhost:8000/picture/${row[2]}`} width={250} height={200}></img>
                    </Link>
                </Col>
                <Col xs={12} md={3}>
                    <Link to={`/watcher/${row[3]}`}>
                        <img className='home' src={`http://localhost:8000/picture/${row[3]}`} width={250} height={200}></img>
                    </Link>
                </Col>
            </Row>

        </Container>
    );
}

export default PictureRow;