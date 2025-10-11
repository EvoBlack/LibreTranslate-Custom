import os
from argostranslate import package, translate
from packaging import version

import libretranslate.language


def boot(load_only=None, update_models=False, install_models=False):
    try:
        # Allow skipping model installation at runtime via environment variable
        if os.environ.get('LT_SKIP_MODEL_INSTALL', '').lower() in ['1', 'true', 'yes', 'y']:
            print("LT_SKIP_MODEL_INSTALL is set; skipping model install/update at runtime")
            
            # FAIL-FAST: Verify models are already installed
            print("Verifying that models are already installed...")
            installed_packages = package.get_installed_packages()
            installed_codes = {pkg.from_code for pkg in installed_packages} | {pkg.to_code for pkg in installed_packages}
            
            if load_only:
                required_codes = set(load_only)
                missing = required_codes - installed_codes
                if missing:
                    error_msg = f"FATAL: Required language models missing: {missing}. Found: {installed_codes}"
                    print(f"[ERROR] {error_msg}")
                    raise RuntimeError(error_msg)
                print(f"[OK] All required models ({load_only}) are installed")
            
            if len(installed_packages) == 0:
                error_msg = "FATAL: No translation models installed! Please install models during Docker build."
                print(f"[ERROR] {error_msg}")
                raise RuntimeError(error_msg)
            
            print(f"[OK] Model verification passed: {len(installed_packages)} packages installed")
            return
        
        # Check if we should install models at runtime
        should_install = os.environ.get('LT_INSTALL_MODELS', '').lower() in ['1', 'true', 'yes', 'y']
        force_install = install_models or should_install
        
        print(f"Starting model installation: force={force_install}, load_only={load_only}")
        
        if update_models:
            check_and_install_models(load_only_lang_codes=load_only, update=update_models)
        else:
            check_and_install_models(force=force_install, load_only_lang_codes=load_only)
            
        print("Model installation completed successfully")
        
        # FAIL-FAST: Verify models were actually installed
        installed_packages = package.get_installed_packages()
        if len(installed_packages) == 0:
            error_msg = "FATAL: Model installation completed but no packages found!"
            print(f"[ERROR] {error_msg}")
            raise RuntimeError(error_msg)
        print(f"[OK] Verification: {len(installed_packages)} packages installed")
        
    except Exception as e:
        print("[ERROR] ERROR during model initialization: %s" % str(e))
        # Re-raise the exception to fail-fast instead of silently continuing
        raise


def check_and_install_models(force=False, load_only_lang_codes=None,update=False):
    installed_packages = package.get_installed_packages()
    print(f"Found {len(installed_packages)} installed packages")
    
    if len(installed_packages) < 2 or force or update:
        # Best-effort: if a local 'samantar' package/directory is present in the project root,
        # try to install it first so we can use a pre-downloaded Marathi model instead of retraining.
        try:
            from pathlib import Path
            import shutil
            import tempfile

            project_root = Path.cwd()
            local_pkg = project_root / "samantar"
            local_pkg_file = project_root / "samantar.argosmodel"
            if local_pkg_file.exists():
                print(f"Found local argos package {local_pkg_file}; installing locally")
                try:
                    package.install_from_path(str(local_pkg_file))
                except Exception as e:
                    print(f"Failed to install local argos package {local_pkg_file}: {e}")
            elif local_pkg.exists():
                # If it's a directory and contains metadata.json, zip it and install as .argosmodel
                if (local_pkg / "metadata.json").exists():
                    print(f"Found local samantar directory at {local_pkg}; packaging and installing")
                    tmpdir = tempfile.mkdtemp(prefix="argos_local_")
                    archive_base = Path(tmpdir) / "samantar_pkg"
                    shutil.make_archive(str(archive_base), 'zip', root_dir=str(local_pkg))
                    archive_path = Path(str(archive_base) + ".zip")
                    argos_path = project_root / "samantar.argosmodel"
                    if argos_path.exists():
                        argos_path.unlink()
                    shutil.move(str(archive_path), str(argos_path))
                    try:
                        package.install_from_path(str(argos_path))
                    except Exception as e:
                        print(f"Failed to install packaged local samantar model: {e}")
                else:
                    print(f"Local samantar path {local_pkg} exists but does not contain metadata.json; skipping local install")
        except Exception:
            # Non-fatal: continue to update remote packages if local install fails
            pass

        # Update package definitions from remote
        print("Updating language models")
        package.update_package_index()

        # Load available packages from local package index
        available_packages = package.get_available_packages()
        installed_packages = package.get_installed_packages()
        print("Found %s models" % len(available_packages))
        if load_only_lang_codes is not None:
            # load_only_lang_codes: List[str] (codes)
            load_only_lang_codes = libretranslate.language.iso2model(load_only_lang_codes)

            # Ensure the user does not use any unavailable language code.
            unavailable_lang_codes = set(load_only_lang_codes)
            for pack in available_packages:
                unavailable_lang_codes -= {pack.from_code, pack.to_code}
            if unavailable_lang_codes:
                raise ValueError(
                    "Unavailable language codes: %s."
                    % ",".join(sorted(unavailable_lang_codes))
                )
            # Keep only the packages that have both from_code and to_code in our list.
            available_packages = [
                pack
                for pack in available_packages
                if pack.from_code in load_only_lang_codes and pack.to_code in load_only_lang_codes
            ]
            if not available_packages:
                raise ValueError("no available package")
            print("Keep %s models" % len(available_packages))
        # Restrict model downloads to English and Hindi
        if load_only_lang_codes is None:
            load_only_lang_codes = ['en', 'hi']

        # Download and install all available packages
        for available_package in available_packages:
            update = False
            if not force:
                for pack in installed_packages:
                    if (
                            pack.from_code == available_package.from_code
                            and pack.to_code == available_package.to_code
                        ):
                        update = True
                        if version.parse(pack.package_version) < version.parse(available_package.package_version):
                            print(
                                f"Updating {available_package} ({pack.package_version}->{available_package.package_version}) ..."
                            )
                            pack.update()
            if not update:
                print(
                    f"Downloading {available_package} ({available_package.package_version}) ..."
                )
                available_package.install()

        # reload installed languages
        libretranslate.language.languages = translate.get_installed_languages()
        print(
            f"Loaded support for {len(translate.get_installed_languages())} languages ({len(available_packages)} models total)!"
        )
