import os
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.sign import signers, fields
from pyhanko.stamp import TextStampStyle
from get_coordinates import get_verified_shells

def sign_with_multiple_identities(input_pdf, final_output):
    coords_map = get_verified_shells(input_pdf)
    
    # Map each role to its specific PFX file
    signature_configs = {
        "SUB CONTRACTOR": {"pfx": "sub_contractor.pfx", "name": "Sub-Contractor QA"},
        "CONTRACTOR":     {"pfx": "contractor.pfx", "name": "Lead QC Inspector"},
        "CLIENT":         {"pfx": "client.pfx", "name": "Client Representative"}
    }
    
    current_in = input_pdf

    for role, config in signature_configs.items():
        target = coords_map.get(role)
        if not target: continue

        temp_out = f"temp_{role.replace(' ', '_')}.pdf"
        
        # Load the SPECIFIC PFX for this role
        signer = signers.SimpleSigner.load_pkcs12(
            pfx_file=config["pfx"], passphrase=b"password123"
        )

        with open(current_in, 'rb') as inf:
            w = IncrementalPdfFileWriter(inf)
            page_height = float(w.root['/Pages']['/Kids'][0].get_object()['/MediaBox'][3])
            
            # Box coords (int conversion for PDF stability)
            box = (int(target[0]), int(page_height - target[3]), 
                   int(target[2]), int(page_height - target[1]))
            print("box:",box)

            field_name = f"{role.replace(' ', '')}Sig"
            fields.append_signature_field(
                w, sig_field_spec=fields.SigFieldSpec(sig_field_name=field_name, box=box)
            )

            pdf_signer = signers.PdfSigner(
                signature_meta=signers.PdfSignatureMetadata(field_name=field_name),
                signer=signer,
                stamp_style=TextStampStyle(
                    stamp_text=f"Digitally Signed by\n{config['name']}\nDate: %(ts)s",
                ),
            )

            with open(temp_out, 'wb') as outf:
                pdf_signer.sign_pdf(w, output=outf)
        
        if current_in != input_pdf: os.remove(current_in)
        current_in = temp_out

    if os.path.exists(final_output): os.remove(final_output)
    os.rename(current_in, final_output)
    print(f"Success! Report fully signed by all three parties: {final_output}")

if __name__ == "__main__":
    for i in range(2,14):
        sign_with_multiple_identities(str(i)+".pdf", "Final_MultiParty_Signed"+str(i)+".pdf")

        
# from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
# from pyhanko.sign import signers, fields
# from pyhanko.sign.signers import PdfSigningSettings
# from pyhanko.stamp import TextStampStyle


# def sign_with_multiple_identities(input_pdf, output_pdf):
#     with open(input_pdf, "rb") as inf:
#         w = IncrementalPdfFileWriter(inf)

#         field_name = "TestSig"

#         fields.append_signature_field(
#             w,
#             sig_field_spec=fields.SigFieldSpec(
#                 sig_field_name=field_name,
#                 box=(38.52, 358.4, 279.77, 485.02)
#             )
#         )

#         signer = ...  # your signer object

#         signing_settings = PdfSigningSettings(
#             allow_hybrid_xrefs=True   # ✅ CORRECT PLACE
#         )

#         pdf_signer = signers.PdfSigner(
#             signature_meta=signers.PdfSignatureMetadata(
#                 field_name=field_name
#             ),
#             signer=signer,
#             stamp_style=TextStampStyle(
#                 stamp_text="Digitally signed\n%(ts)s"
#             ),
#             signing_settings=signing_settings
#         )

#         with open(output_pdf, "wb") as outf:
#             pdf_signer.sign_pdf(w, output=outf)
