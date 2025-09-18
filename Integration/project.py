from flask import Flask ,jsonify,request
from Core.db_util_postgresql import PostgreSQLClient


app =  Flask(__name__)
db_client = PostgreSQLClient(
    db_host="localhost",
    db_name="win1",
    db_user="postgres",
    db_password="mainsjee008@", # server = root
    db_port=5432
)
#  API to fetch the data from the table project 
@app.route('/project/selectall', methods=['GET'])
def select_all_projects():
    try:
        result_set = db_client.execute_stored_procedure_with_cursor('sp_select_projects')
        if result_set:
            return jsonify({'list': result_set}), 200
        else:
            return jsonify({'message': 'No projects found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# APT to fetch project by project code 
@app.route('/project/selectbycode', methods=['GET'])
def select_project_by_code():
    try:
        project_code = request.args.get('project_code')
        if not project_code:
            return jsonify({'error': 'project_code parameter is required'}), 400
        
        result_set = db_client.execute_stored_procedure_with_cursor(
            'sp_select_project_by_code',
            cursor_name="select_by_code_cursor",
            params=(project_code,)
        )
        if result_set:
            return jsonify({'list': result_set}), 200
        else:
            return jsonify({'message': 'No project found for the given project_code'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# APT to update and insert the data in database 










'''
import os
import random
import string
from datetime import datetime
from flask import Flask, request, jsonify

# Ensure files save in 'uploadFiles' folder inside the Integration directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # Directory where this script resides (Integration)
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploadFiles')
app.config['UPLOAD_FOLDER'] = UPLOAD_DIR

# Helper function to validate date format
def validate_date(date_str):
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False

# Helper function to generate random filename
def generate_random_filename(extension):
    random_str = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
    return f"{random_str}.{extension}"

# Function to check if the file extension is allowed
def allowed_file(filename):
    allowed_extensions = {'pdf', 'png', 'jpg', 'jpeg'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

@app.route('/project/upsert', methods=['POST'])
def upsert_project():
    try:
        data = request.form

        input_project_code = data.get('input_project_code')
        if not input_project_code:
            return jsonify({'error': 'Project code is required'}), 400
        
        # Extract all fields
        epc_contract_no = data.get('epc_contract_no')
        epc_contract_last_date = data.get('epc_contract_last_date')
        project_name = data.get('project_name')
        project_capacity = data.get('project_capacity')
        project_description = data.get('project_description')
        project_type = data.get('project_type')
        project_ownership = data.get('project_ownership')
        project_location = data.get('project_location')
        project_state = data.get('project_state')
        project_country = data.get('project_country')
        created_by = data.get('created_by')
        updated_by = data.get('updated_by')
        project_manager_employee_id = data.get('project_manager_employee_id')
        epc_price = data.get('epc_price')
        epc_duration_months = data.get('epc_duration_months')
        bbu_number = data.get('bbu_number')
        scheduled_commission_date = data.get('scheduled_commission_date')
        po_number = data.get('po_number')
        onm_period = data.get('onm_period')
        sub_station_location = data.get('sub_station_location')
        epc_number = data.get('epc_number')
        date_of_award = data.get('date_of_award')
        isactive = data.get('isactive')
        isdeleted = data.get('isdeleted')
        existing_pdf_filename = data.get('existing_pdf_filename')

        # Validate dates
        if scheduled_commission_date and not validate_date(scheduled_commission_date):
            return jsonify({'error': 'Invalid scheduled_commission_date format. Use YYYY-MM-DD.'}), 400
        if date_of_award and not validate_date(date_of_award):
            return jsonify({'error': 'Invalid date_of_award format. Use YYYY-MM-DD.'}), 400

        # Ensure upload folder exists
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

        # Handle file upload
        pdf_upload = request.files.get('pdf_upload')
        filename = existing_pdf_filename

        if pdf_upload and pdf_upload.filename != '':
            if not allowed_file(pdf_upload.filename):
                return jsonify({'error': 'Invalid file type. Allowed types: pdf, png, jpg, jpeg.'}), 400
            
            # Delete old file
            if existing_pdf_filename:
                old_file_path = os.path.join(app.config['UPLOAD_FOLDER'], existing_pdf_filename)
                if os.path.exists(old_file_path):
                    try:
                        os.remove(old_file_path)
                    except OSError as e:
                        print(f"Error deleting old file: {e}")
            
            ext = pdf_upload.filename.rsplit('.', 1)[1].lower()
            filename = generate_random_filename(ext)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            pdf_upload.save(file_path)

        # Prepare params for stored procedure
        params = [
            input_project_code,
            epc_contract_no,
            epc_contract_last_date,
            project_name,
            project_capacity,
            project_description,
            project_type,
            project_ownership,
            project_location,
            project_state,
            project_country,
            int(created_by) if created_by else None,
            int(updated_by) if updated_by else None,
            int(project_manager_employee_id) if project_manager_employee_id else None,
            float(epc_price) if epc_price else None,
            int(epc_duration_months) if epc_duration_months else None,
            bbu_number,
            scheduled_commission_date,
            po_number,
            onm_period,
            filename,
            sub_station_location,
            epc_number,
            date_of_award,
            isactive.lower() == 'true' if isactive else None,
            isdeleted.lower() == 'true' if isdeleted else None
        ]

        # Call stored procedure
        result_project_code = db_client.execute_stored_procedure_with_out_params(
            'sp_upsert_project',
            params
        )

        return jsonify({
            'message': 'Project upserted successfully',
            'result_project_code': result_project_code,
            'saved_file': filename
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
'''




@app.route('/project/upsert', methods=['POST'])
def upsert_project():
    try:
        data = request.get_json()

        input_project_code = data.get('input_project_code', None)
        epc_contract_no = data.get('epc_contract_no')
        epc_contract_last_date = data.get('epc_contract_last_date')
        project_name = data.get('project_name')
        project_capacity = data.get('project_capacity')
        project_description = data.get('project_description')
        project_type = data.get('project_type')
        project_ownership = data.get('project_ownership')
        project_location = data.get('project_location')
        project_state = data.get('project_state')
        project_country = data.get('project_country')
        created_by = data.get('created_by')
        updated_by = data.get('updated_by')
        project_manager_user_id = data.get('project_manager_user_id')

        result_project_code = db_client.execute_stored_procedure_with_out_params(
            'sp_upsert_project',
            [
                input_project_code, epc_contract_no, epc_contract_last_date, project_name,
                project_capacity, project_description, project_type, project_ownership,
                project_location, project_state, project_country, created_by, updated_by,
                project_manager_user_id
            ]
        )
        return jsonify({'message': 'Project upserted successfully', 'result_project_code': result_project_code}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500






'''@app.route('/project/upsert', methods=['POST'])
def upsert_project():
    try:
        data = request.get_json()

        input_project_code = data.get('input_project_code', None)
        epc_contract_no = data.get('epc_contract_no')
        epc_contract_last_date = data.get('epc_contract_last_date')
        project_name = data.get('project_name')
        project_capacity = data.get('project_capacity')
        project_description = data.get('project_description')
        project_type = data.get('project_type')
        project_ownership = data.get('project_ownership')
        project_location = data.get('project_location')
        project_state = data.get('project_state')
        project_country = data.get('project_country')
        created_by = data.get('created_by')
        updated_by = data.get('updated_by')
        project_manager_user_id = data.get('project_manager_user_id')

        result_project_code = db_client.execute_stored_procedure_with_out_params(
            'sp_upsert_project',
            [
                input_project_code, epc_contract_no, epc_contract_last_date, project_name,
                project_capacity, project_description, project_type, project_ownership,
                project_location, project_state, project_country, created_by, updated_by,
                project_manager_user_id
            ]
        )
        return jsonify({'message': 'Project upserted successfully', 'result_project_code': result_project_code}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500'''

# API to delete the existing project
@app.route('/project/delete', methods=['DELETE'])
def delete_project():
    try:
        data = request.get_json()
        project_code = data.get('project_code')
        
        if not project_code:
            return jsonify({'error': 'project_code is required'}), 400
        db_client.execute_stored_procedure('sp_project_delete', [project_code])
        
        return jsonify({'message': f'Project with code {project_code} has been deleted successfully.'}), 200    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

#Table mdl_setup_field

#API to fetch all data from table mdl_setup_field 
@app.route('/mdl/selectall',methods=['GET'])
def select_all_field():
    try:
        result_set = db_client.execute_stored_procedure_with_cursor('sp_select_mdl_setup_field')
        if result_set:
            return jsonify({'list': result_set}), 200
        else:
            return jsonify({'message': 'No Field  found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

#API to fetch field by id 
@app.route('/mdl/selectbyid', methods=['GET'])
def select_field_by_id():
    try:
        id = request.args.get('id')
        if not id :
            return jsonify({'error':'id parameter is required'}),400
        
        result_set = db_client.execute_stored_procedure_with_cursor(
            'sp_select_mdl_setup_field_by_id',
            cursor_name="select_by_id",
            params=(id,))
        if result_set:
            return jsonify({'list': result_set}),200
        else:
            return jsonify({'message': 'No project found for the given id'}),404
    except Exception as e:
        return jsonify({'error': str(e) })
    
#API to update and insert the data in database 
@app.route('/mdl/upsert', methods=['POST'])
def upsert_field():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No input data provided'}), 400
        
        p_id = data.get('id', None)
        p_project_code = data.get('project_code')
        p_drawing_document_title = data.get('drawing_document_title')
        p_pre_requisites = data.get('pre_requisites')
        p_department = data.get('department')
        p_document_type = data.get('document_type')
        p_seci_drawing_document_no = data.get('seci_drawing_document_no')
        p_label = data.get('label')
        p_proposed_date_of_submission = data.get('proposed_date_of_submission')
        p_description = data.get('description')
        p_created_by = data.get('created_by')
        p_isactive = data.get('isactive', True)
        p_isdeleted = data.get('isdeleted', False)

        required_fields = ['project_code', 'drawing_document_title', 'department', 'document_type', 'created_by']
        missing_fields = [field for field in required_fields if data.get(field) is None]
        if missing_fields:
            return jsonify({'error': f'Missing required fields: {", ".join(missing_fields)}'}), 400
        db_client.execute_stored_procedure(
            proc_name='sp_upsert_mdl_setup_field',
            params=[
                p_id,p_project_code,p_drawing_document_title,p_pre_requisites,p_department,
                p_document_type,p_seci_drawing_document_no,p_label,p_proposed_date_of_submission,
                p_description,p_created_by,p_isactive,p_isdeleted
            ]
        )
        return jsonify({'message': 'Record upserted successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# API to delete the existing project
@app.route('/mdl/delete', methods=['DELETE'])
def delete_mdl():
    try:
        data = request.get_json()
        project_code = data.get('project_code')

        if not project_code:
            return jsonify({'error': 'project_code is required '}),400
        db_client.execute_stored_procedure('sp_mdl_setup_field_delete',[project_code])

        return jsonify({'message': f'Project with code {project_code} has been deleted successfully.'}),200
    except Exception as e:
        return jsonify({'error': str(e)}),500

#TABLE mdl_files 
#API to insert data in table mdl_files 
@app.route('/user/mdl/insert', methods=['POST'])
def insert_mdl_file():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error':'Input data is required'}),400
    
        p_user_id = data.get('user_id')
        p_mdl_setup_field_id = data.get('mdl_setup_field_id')
        p_filename = data.get('filename')
        p_original_filename = data.get('original_filename')
        p_description = data.get('description')
        required_fields = ['user_id', 'mdl_setup_field_id', 'filename', 'original_filename', 'description']
        missing_fields= [field for field in required_fields if data.get(field) is None]

        if missing_fields:
            return jsonify({'error':f'missing required fields:{",".join(missing_fields)}'}),400
        db_client.execute_stored_procedure(
            proc_name='sp_insert_mdl_files',
            params=[   p_user_id, p_mdl_setup_field_id, p_filename,
                p_original_filename, p_description]
        )
        return jsonify({'message':'Record inserted successfully'}),200

    except Exception as e:
        # logger.error(f"Error inserting record: (e)")
        return jsonify({'error': str(e)}),500

#API to update record in table mdl_files
@app.route('/user/mdl/update',methods=['POST'])
def update_mdl_files():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Input data is required '}),400
        p_file_id = data.get('file_id')
        p_user_id =data.get('user_id')
        p_mdl_setup_field_id =data.get('mdl_setup_field_id')
        p_filename = data.get('filename')
        p_original_filename=data.get('original_filename')
        p_description = data.get('description')

        required_fields = ['file_id','user_id','mdl_setup_field_id',
        'filename','original_filename','description']
        missing_fields = [field for field in required_fields if data.get(field) is None]

        if missing_fields:
            return jsonify({'error':f'missing required fields:{",".join(missing_fields)}'}),400
        db_client.execute_stored_procedure(
            proc_name='sp_update_mdl_files',
            params=[    p_file_id,p_user_id,p_mdl_setup_field_id,p_filename,
            p_original_filename,p_description ]
        )
        return jsonify({'message':' Record Updated successfully'}),200
    except Exception as e:
        return jsonify({'error':str(e)}),500

#API to delete the existing record in mdl_files
@app.route('/user/mdl/delete',methods=['DELETE'])
def delete_mdl_files():
    try:
        data = request.get_json()
        file_id = data.get('file_id')

        if not file_id:
            return jsonify({'error': 'file_id is required '}),400
        db_client.execute_stored_procedure('sp_delete_mdl_files',[file_id])

        return jsonify({'message': f'Project with code {file_id} has been deleted successfully.'}),200
    except Exception as e:
        return jsonify({'error': str(e)}),500

if __name__ == '__main__':
    app.run(debug = True)
