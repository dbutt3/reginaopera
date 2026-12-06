import json
import os
import re
import requests
from PIL import Image
from PIL.ExifTags import TAGS
from datetime import datetime, timezone

# --- Configuration ---
# Base URL for the images, converted from FTP to HTTPS as requested
BASE_URL = "https://www.reginaopera.org/images/"

# List of image filenames extracted from your provided FTP links
IMAGE_FILENAMES = [
    "2014-15%20Postcard%20Seville_small.jpg",
    "2021-06-06%20Free%20Concert.jpg",
    "2021-06-26%20Free%20Concert%20photo%20strip.jpg",
    "2024-04-04%20Donor%20Logo%20Strip.jpg",
    "2025%20Winter%20Gala%20Photo%20Strip.jpg",
    "2025-09%20Donor%20Logo%20Strip.jpg",
    "640px-Georges_bizet.jpg",
    "AIDA%20%20POSTCARD.jpg",
    "Aida%20Hilaire%205-12-18.jpg",
    "Aida%20still.jpg",
    "AidaScoreCover_cropped.jpg",
    "BOBK%202020%20Logo.jpg",
    "BOBK-19-LOGO.png",
    "BOBK2023-logo_Empire_New_AT.jpg",
    "Ballo%202014%20postcard%20FRONT.jpg",
    "BalloLineArt.png",
    "Barber%202015%20postcard%20small.jpg",
    "Best%20of%20Bklyn%20winners_logo_2024.jpg",
    "Best%20of%20Brooklyn%20logo%20no%20year.jpg",
    "BestOfBrooklynWeBeenNominated-2025.jpg",
    "BestOfBrooklyn_Nom_logo_2026.jpg",
    "BestOfBrooklyn_Nom_logo_2027.jpg",
    "BloombergConnects_PrimaryWordmark_Black_lg.jpg",
    "BloombergConnects_PrimaryWordmark_Black_sm.jpg",
    "Boheme%202019%20cover%20image.jpg",
    "Boheme%20poster%20cropped.jpg",
    "Boheme2012Postcard.jpg",
    "Boheme_2012_Act1_Noggle_Boley_photoSchowerer.jpg",
    "Boheme_2012_Act2_supertitle.jpg",
    "Boheme_2012_Act4_Noggle_Boley_photoSchowerer.jpg",
    "Bohemians_Flores_Heo_Kim_Jo.jpg",
    "BostonMapCropped.jpg",
    "ButterflyRicordiPoster.jpg",
    "Carmen%2011-16-2019%20dress%20-%20Steven%20Pisano.jpg",
    "Carmen%2011-17-2019%20dress%20-%20photo%20by%20Marianna%20Coleman.jpg",
    "Carmen%20Score%20Cover%20revised.jpg",
    "Carmen2015Postcard.jpg",
    "Carmen2015Postcardsm.jpg",
    "ChelseaOperalogo_gold.jpg",
    "Citizens%20Philanthropic%20Logo%20bw%20resized.png",
    "December%206%202021%20Hadassah%20Concert%20program%20%26%20bios-1.jpg",
    "Destination%20Brooklyn%202022-%203%20Logos.jpeg",
    "Dilara%20Unsal%20-%202021%20photo.jpg",
    "Dime-Best-Of-Brooklyn-Logo-Retna.png",
    "Don%20G%202016%20cover%20image.jpg",
    "Don%20Giovanni%202016%20Postcard%20Front.jpg",
    "DonGiovanniFirstEditionCover_cropped_resized.jpg",
    "Donate_Now_sm.jpg",
    "Donor%20Logo%20Strip%202019.jpg",
    "Donor%20Logo%20Strip%202023.png",
    "DonorLogoStripSept2014.png",
    "Elixir%202017%20Graphic.jpg",
    "Elixir%202017%20Postcard%20Front%20resized.jpg",
    "Figaro%202013%20Postcard.jpg",
    "Gcmenotti.jpg",
    "HG%20postcard%20front%20revised.png",
    "HGOldScoreCover_cropped.jpg",
    "Humperdinck_Postcard-1910_cropped.jpg",
    "IMG_3760.jpg",
    "IMG_3761.jpg",
    "IMG_3763.jpg",
    "IMG_3766.jpg",
    "IMG_3768.jpg",
    "IMG_3770.jpg",
    "IMG_3773.jpg",
    "IMG_3775.jpg",
    "Instagram_Glyph_Gradient%20small%20white%20fill.jpg",
    "International%20Disabled%20Symbol.jpg",
    "JGcF84ax1.php", # Note: This may not be a direct image
    "Lindell%20Carter%20-%20Headshot%20-%20Feb%202017%281%29.jpg",
    "Lucia%20Graphic.jpg",
    "Lucia2016PostcardFront_sm.jpg",
    "MMNY-Logo2_inverted.jpg",
    "MMNY-Logo2_inverted_resized.jpg",
    "ManonLescautPostcardFront.jpg",
    "Mascagni.jpg",
    "Menotti%202022%20Program%20Cover.png",
    "MerryWidowGraphic.png",
    "Mimi%20dying%20Boheme%202022%20Pisano.jpg",
    "Mom_ReginaOperaLucia_c1985.jpg",
    "MuseScore%204%20voice%20tools.jpg",
    "NBO8v3R9.aspx", # Note: This may not be a direct image
    "NYOA_2021.png",
    "NYOA_logo_sm.jpg",
    "NYOF_Event.png",
    "NYOF_Event_2017_Light_Color.png",
    "NYOFest_COLOR_ON_LIGHT_web.png",
    "NYOperaFest2022_sm.png",
    "NYVirtualOperaFest-logo.jpg",
    "OLPH%20map%202022.png",
    "OLPH_01_300.jpg",
    "OLPH_01_500.jpg",
    "OLPH_02_500.jpg",
    "Pagliacci%202014%20Postcard%20Front.jpg",
    "Phyllis%20Falletta%20cropped.jpg",
    "Regina-Logo-HiRes-White-Small.jpg",
    "ReginaMontage.jpg",
    "Rigoletto%202014%20Postcard%20Front.jpg",
    "Rigoletto_5-17-2014_HakjoonKim_sm.jpg",
    "Schicchi%20score%20cover.jpg",
    "ServaSuorPostcardFront.jpg",
    "SevilleMapCropped.jpg",
    "Sigmund_Romberg_1949.jpg",
    "Student%20Prince%20program%20graphic.jpg",
    "Tosca%202024%20postcard%20front%20cropped.jpg",
    "ToscaFirstEditionScoreCover.jpg",
    "Tosca_2010_curtain.jpg",
    "Tosca_Act2_11-21-2010_photobySchowerer.JPG",
    "Traviata2013PostcardImage.jpg",
    "TraviataRicordiScoreCover_resized.jpg",
    "Traviata_Act1_regina%206-1-13%20015_photobySchowerer_600px.jpg",
    "Traviata_Act1_regina%206-1-13%20015_photobySchowerer_700px.jpg",
    "TrovatoreScoreCover_cropped.jpg",
    "Turandot%20Score%20Cover.jpg",
    "WNYCStarsm.jpg",
    "X%20logo%20white%20on%20black%20nontransparent.jpg",
    "_LPT2.AFSg39p.asp", # Note: This may not be a direct image
    "_nul.YJBKFJ5555images.asp", # Note: This may not be a direct image
    "act1.gif",
    "act2.gif",
    "alex_g.jpg",
    "benucci.gif",
    "bestOfBrooklyn_2026_Winners_Logo.jpg",
    "bizet.jpg",
    "bobk-21-nomlogo.jpg",
    "boheme1.gif",
    "boheme4.gif",
    "boheme5.gif",
    "boheme5sm.gif",
    "boheme_2012_01.jpg",
    "boheme_2012_01_sm.jpg",
    "boheme_2012_02.jpg",
    "boheme_2012_02_sm.jpg",
    "boheme_2012_03.jpg",
    "boheme_2012_03_sm.jpg",
    "boheme_2012_04.jpg",
    "boheme_2012_04_sm.jpg",
    "bohpho1.gif",
    "bohpho2.gif",
    "brooklynchamberlogo.jpg",
    "butterfly_2011_01.jpg",
    "butterfly_2011_01_small.jpg",
    "butterfly_2011_02.jpg",
    "butterfly_2011_02_small.jpg",
    "butterfly_2011_03.jpg",
    "butterfly_2011_03_small.jpg",
    "butterfly_2011_04.jpg",
    "butterfly_2011_04_small.jpg",
    "butterfly_2011_letter.jpg",
    "buy-tickets_sm.jpg",
    "carmen_galli-marie.gif",
    "caruso_manrico.jpg",
    "carusocanio.jpg",
    "carusoduke.jpg",
    "cav.jpg",
    "cav2.jpg",
    "concert3-8-09.jpg",
    "deluca_schicchi.gif",
    "donizetti.jpg",
    "elixirlibrettocover_cropped_resized.jpg",
    "f_logo.jpg",
    "f_logo_RGB-Blue_58_resized.png",
    "f_logo_RGB-Blue_58_resized2.png",
    "facebook-logo-sm.jpg",
    "farrar_tosca.png",
    "galli-curci_violetta.png",
    "galli-curci_violetta_sm.png",
    "geisha.jpg",
    "gilbert.jpg",
    "give_sm.jpg",
    "gotta_2.jpg",
    "hanselbw.jpg",
    "hoffman-reh.jpg",
    "hoffman_contact.jpg",
    "hoffmann_2011_01.jpg",
    "hoffmann_2011_01_small.jpg",
    "hoffmann_2011_02.jpg",
    "hoffmann_2011_02_small.jpg",
    "hoffmann_2011_03.jpg",
    "hoffmann_2011_03_small.jpg",
    "hoffmann_2011_04.jpg",
    "hoffmann_2011_04_small.jpg",
    "hoffmann_story.jpg",
    "isaac_talazac_hoffmann1881.jpg",
    "lablache.jpg",
    "lehar.jpg",
    "leoncavallo_sm.jpg",
    "logos.jpg",
    "luciaoldscore_resized.jpg",
    "manonbwgraphic.png",
    "manonlescautoldscore_resized.jpg",
    "mbphot1.jpg",
    "mbphot2.JPG",
    "mbphot3.JPG",
    "mbphot4.JPG",
    "mephistopheles.jpg",
    "merrywidowoldscore_resized.jpg",
    "mik_tree.gif",
    "mikado_entry.gif",
    "mozart.jpg",
    "mozart_sm.jpg",
    "olph_bus_map.png",
    "olph_sm_1.jpg",
    "olph_sm_600px.jpg",
    "opera_hi1.wmv", # Video file, will be skipped
    "pagliacci_2014_rohm.png",
    "photostrip.jpg",
    "puccini.jpg",
    "reginaOperaCompany_digital_website.black.png",
    "rfconcert10-18-2015.jpg",
    "rossini.jpg",
    "sammarco_figaro.png",
    "schicchi-pisano.jpg",
    "schicchi_weeping.jpg",
    "scotti-don-giovanni.jpg",
    "serva01_hylton_ryan_petrova.jpg",
    "serva_2013_01.jpg",
    "serva_2013_01_sm.jpg",
    "serva_2013_02.jpg",
    "serva_2013_02_sm.jpg",
    "serva_2013_03.jpg",
    "serva_2013_03_sm.jpg",
    "serva_2013_04.jpg",
    "serva_2013_04_sm.jpg",
    "staff.htm", # HTML file, will be skipped
    "strauss.jpg",
    "sullivan.jpg",
    "sunsetparktree.jpg",
    "suor01_heyn_petrova.jpg",
    "suor_2013_01.jpg",
    "suor_2013_01_sm.jpg",
    "suor_2013_02.jpg",
    "suor_2013_02_sm.jpg",
    "suor_2013_03.jpg",
    "suor_2013_03_sm.jpg",
    "suor_2013_04.jpg",
    "suor_2013_04_sm.jpg",
    "suor_premiere_sm.jpg",
    "supertitle.jpg",
    "tabarro%20poster%20cropped.jpg",
    "tamagno.jpg",
    "toscacover.jpg",
    "traviata_2013_01.jpg",
    "traviata_2013_01_sm.jpg",
    "traviata_2013_02.jpg",
    "traviata_2013_02_sm.jpg",
    "traviata_2013_03.jpg",
    "traviata_2013_03_sm.jpg",
    "traviata_2013_04.jpg",
    "traviata_2013_04_sm.jpg",
    "tricks.jpg",
    "twitter-logo-sm.jpg",
    "verdi.gif",
    "winners_logo_2025.jpg",
    "x-logo-black-sm.png",
    "x-logo-black_sm.jpg",
]

# --- Helper Functions ---

def extract_date_from_filename(filename):
    """Attempts to extract a date from the filename (e.g., YYYY-MM-DD)."""
    # Pattern for YYYY-MM-DD or YYYY-MM or YYYY
    match = re.search(r'(\d{4})[-_](\d{2})[-_](\d{2})', filename)
    if match:
        year, month, day = match.groups()
        try:
            return datetime(int(year), int(month), int(day), tzinfo=timezone.utc).isoformat()
        except ValueError:
            pass # Invalid date components
    # Pattern for just YYYY
    match = re.search(r'(\d{4})', filename)
    if match:
        year = match.group(1)
        try:
            return datetime(int(year), 1, 1, tzinfo=timezone.utc).isoformat()
        except ValueError:
            pass
    return None

def get_exif_data(image):
    """Extracts EXIF data from a PIL Image object."""
    exif_data = {}
    try:
        info = image.getexif()
        if info:
            for tag_id, value in info.items():
                tag = TAGS.get(tag_id, tag_id)
                if tag == "DateTimeOriginal":
                    try:
                        # EXIF format: "YYYY:MM:DD HH:MM:SS"
                        dt = datetime.strptime(value, "%Y:%m:%d %H:%M:%S")
                        exif_data['captured_at'] = dt.replace(tzinfo=timezone.utc).isoformat()
                    except (ValueError, TypeError):
                        pass
                # You can add more tags here if needed (e.g., 'Artist' for attribution)
    except Exception:
        pass # EXIF data is often unreliable
    return exif_data

def generate_tags(filename, image_info, exif_data):
    """Generates a list of tags based on filename, image format, and EXIF data."""
    tags = set()
    filename_lower = filename.lower()

    # Tags based on keywords in the filename
    keyword_map = {
        'logo': 'logo', 'postcard': 'postcard', 'program': 'program',
        'concert': 'concert', 'gala': 'gala', 'donor': 'donor',
        'headshot': 'portrait', 'score': 'score', 'cover': 'cover',
        'map': 'map', 'strip': 'photo-strip', 'photo': 'photograph',
        'boheme': 'opera-boheme', 'carmen': 'opera-carmen',
        'tosca': 'opera-tosca', 'aida': 'opera-aida',
        'figaro': 'opera-figaro', 'traviata': 'opera-traviata',
        'rigoletto': 'opera-rigoletto', 'butterfly': 'opera-butterfly',
        'pagliacci': 'opera-pagliacci', 'serva': 'opera-serva',
        'suor': 'opera-suor', 'hoffmann': 'opera-hoffmann',
        'lucia': 'opera-lucia', 'elixir': 'opera-elixir',
        'giovanni': 'opera-giovanni', 'manon': 'opera-manon',
        'turandot': 'opera-turandot', 'trovatore': 'opera-trovatore',
        'merry': 'opera-merrywidow', 'student': 'opera-studentprince',
        'mikado': 'opera-mikado', 'geisha': 'opera-geisha',
        'nyof': 'festival', 'nyoa': 'festival',
    }
    for keyword, tag in keyword_map.items():
        if keyword in filename_lower:
            tags.add(tag)

    # Tag based on image format
    if 'format' in image_info:
        tags.add(image_info['format'].lower())

    # Tag if EXIF data contains a date
    if 'captured_at' in exif_data:
        tags.add('has-exif-date')

    # Tag for small images (e.g., icons)
    if 'width' in image_info and 'height' in image_info:
        if image_info['width'] < 100 and image_info['height'] < 100:
            tags.add('icon')

    return list(tags)

def analyze_image(url, filename):
    """Downloads and analyzes a single image, returning a metadata dictionary."""
    try:
        # Use a user-agent to be polite and avoid potential blocks
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status() # Raise an exception for bad status codes

        # Check if the content is actually an image
        content_type = response.headers.get('Content-Type', '')
        if not content_type.startswith('image/'):
            return None, f"Skipped: Non-image content type ({content_type})"

        # Use BytesIO to work with the image data in memory
        from io import BytesIO
        with BytesIO(response.content) as buffer:
            with Image.open(buffer) as img:
                img.verify() # Verify the image file
                img = Image.open(buffer) # Reopen after verify

                # Basic image info
                width, height = img.size
                mime_type = Image.MIME.get(img.format, f"image/{img.format.lower()}")
                image_format = img.format

                # Extract EXIF data
                exif_data = get_exif_data(img)

                # Determine captured_at
                captured_at = exif_data.get('captured_at')
                if not captured_at:
                    captured_at = extract_date_from_filename(filename)

                # Generate tags
                image_info = {'width': width, 'height': height, 'format': image_format}
                tags = generate_tags(filename, image_info, exif_data)

                # Clean title from filename
                title = filename
                # Remove URL encoding and common suffixes
                title = requests.utils.unquote(title)
                title = re.sub(r'_(small|sm|lg|cropped|resized|revised|\d+px)', '', title, flags=re.IGNORECASE)
                title = os.path.splitext(title)[0].replace('_', ' ').replace('-', ' ').strip()

                media_item = {
                    "media_id": f"med_{hash(url) & 0xffffffff:x}", # Simple unique ID based on URL
                    "type": "image",
                    "title": title,
                    "url": url,
                    "thumbnail_url": url, # No separate thumbnail, use original
                    "mime_type": mime_type,
                    "dimensions": {
                        "width": width,
                        "height": height
                    },
                    "tags": tags,
                    "captured_at": captured_at,
                    "source": {
                        "provider": "reginaopera.org",
                        "attribution": "Regina Opera"
                    }
                }
                return media_item, None
    except requests.exceptions.RequestException as e:
        return None, f"Request failed: {e}"
    except Exception as e:
        return None, f"Analysis failed: {e}"

# --- Main Logic ---

def main():
    """Main function to process all images and generate the JSON."""
    print(f"Starting analysis of {len(IMAGE_FILENAMES)} potential images...")
    media_items = []
    skipped_count = 0

    for filename in IMAGE_FILENAMES:
        # Skip known non-image files early to save time
        if filename.lower().endswith(('.wmv', '.asp', '.htm', '.html', '.php')):
            print(f"Skipped (known non-image): {filename}")
            skipped_count += 1
            continue

        url = BASE_URL + filename
        print(f"Processing: {url}")
        media_item, error = analyze_image(url, filename)

        if media_item:
            media_items.append(media_item)
            print(f"  -> Success: {media_item['title']} ({media_item['dimensions']['width']}x{media_item['dimensions']['height']})")
        else:
            print(f"  -> {error}")
            skipped_count += 1

    # Construct the final JSON object
    output_data = {
        "schema_version": "1.0",
        "project": "My Media Library",
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "collections": [
            {
                "collection_id": "col_001",
                "title": "Regina Opera Image Collection",
                "description": "Photos and graphics from reginaopera.org",
                "cover_media_id": media_items[0]['media_id'] if media_items else None,
                "items": media_items
            }
        ]
    }

    # Write to file
    output_filename = "media_library.json"
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)

    print("\n--- Analysis Complete ---")
    print(f"Successfully analyzed: {len(media_items)} images")
    print(f"Skipped or failed: {skipped_count} items")
    print(f"Results saved to: {output_filename}")

if __name__ == "__main__":
    main()
