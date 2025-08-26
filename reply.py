import os

from flask import Flask
from flask import request
from flask import jsonify

from models import database
from models import Package
from models import Delivery

from configuration import Configuration

import utilities

application = Flask ( __name__ )
application.config.from_object ( Configuration )

database.init_app ( application )

@application.route ( "/", methods = ["get"] )
def total_delivery_price():
    start= request.args.get("start")
    end= request.args.get("end")

    from datetime import datetime
    query=Package.query
    if start and end:
        try:
            start_date=datetime.strptime(start,'%Y-%m-%d')
            end_date=datetime.strptime(end,'%Y-%m-%d')
            query = query.filter(
    Package.arrival_date < end_date,
    Package.arrival_date > start_date).all()
        except ValueError:
            return jsonify({'FormatDatuma je Y-M-D': total})
            
            
    

    total= sum([p.delivery_price for p in query])
    return jsonify({'total_delivery_price': total})


if ( __name__ == "__main__" ):
    PORT = os.environ["PORT"] if ( "PORT" in os.environ ) else "5000"
    HOST = "0.0.0.0" if ( "PRODUCTION" in os.environ ) else "localhost"

    application.run ( debug = True, port = PORT, host = HOST )
