import os

from flask import Flask
from flask import jsonify
from flask import request

from models import database
from models import Package
from models import Delivery
from models import Coupons
from datetime import datetime

from configuration import Configuration

import utilities

application = Flask ( __name__ )
application.config.from_object ( Configuration )

database.init_app ( application )

@application.route ( "/create_pay_invoice/<int:delivery_id>/<customer_address>", methods = ["GET"] )
def create_pay_invoice ( delivery_id, customer_address ):
    delivery = Delivery.query.filter ( Delivery.id == delivery_id ).one ( ) 

    if ( not delivery ):
        return ( "Invalid delivery id!", 400 )

    code=request.args.get("code",type=int)
    
    package = Package.query.join ( Package.delivery ).filter ( Delivery.id == delivery_id ).one ( )

    tip=request.args.get("tip", default=0, type=int)

    
    price=package.delivery_price
    c1,c2,c3,c4 =[int(x) for x in str(code)]
    if(not code or c4!= (c1+c2+c3)%7):
         return jsonify ( {"bad code":( (c1+c2+c3)%7)})
    
    used= Coupons.query.filter(Coupons.code==code).one()
    

    delivery.tip = tip
    used.used=1
    database.session.commit()

    web3 = utilities.get_web3 ( )

    abi = utilities.read_file ( "./output/Delivery.abi" )

    contract = web3.eth.contract ( address = delivery.contract_address, abi = abi )

    if(used and used.used==0):
        price=int(float(price) * 0.8)

        transaction = contract.functions.pay (tip ).build_transaction ({
            "from": customer_address,
            "value": price + tip,
            "nonce": web3.eth.get_transaction_count ( customer_address ),
            "gasPrice": 1
        })
    else:
        transaction = contract.functions.pay_w_cupon(tip ,price).build_transaction ({
            "from": customer_address,
            "value": price + tip,
            "nonce": web3.eth.get_transaction_count ( customer_address ),
            "gasPrice": 1
        })
        

    return jsonify ( transaction = transaction )




@application.route ( "/create_confirm_delivery_invoice/<int:delivery_id>/<customer_address>", methods = ["GET"] )
def create_confirm_delivery_invoice ( delivery_id, customer_address ):
    delivery = Delivery.query.filter ( Delivery.id == delivery_id ).one ( ) 

    if ( not delivery ):
        return ( "Invalid delivery id!", 400 )

    abi = utilities.read_file ( "./output/Delivery.abi" )

    web3 = utilities.get_web3 ( )

    contract = web3.eth.contract ( address = delivery.contract_address, abi = abi )

    transaction = contract.functions.confirm_delivery ( ).build_transaction ({
        "from": customer_address,
        "nonce": web3.eth.get_transaction_count ( customer_address ),
        "gasPrice": 1
    })

    return jsonify ( transaction = transaction )

   


if ( __name__ == "__main__" ):
    PORT = os.environ["PORT"] if ( "PORT" in os.environ ) else "5000"
    HOST = "0.0.0.0" if ( "PRODUCTION" in os.environ ) else "localhost"

    application.run ( debug = True, port = PORT, host = HOST )


date_str = '02-03-2020'
dt = datetime.strptime(date_str, '%d-%m-%Y')

print(dt)
print("\n")
#print(datetime.fromtimestamp(date))


