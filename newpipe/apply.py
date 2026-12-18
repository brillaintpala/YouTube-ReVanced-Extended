"""Apply the Study overlay to a clean NewPipe v0.29.3 source tree."""
from pathlib import Path
import shutil
import sys

app = Path(sys.argv[1]) / 'app'
java = app / 'src/main/java/org/schabi/newpipe'

def replace(file, old, new):
    text = file.read_text()
    assert text.count(old) == 1, (file, old)
    file.write_text(text.replace(old, new))

replace(app / 'build.gradle.kts', '        release {\n', '''        release {
            applicationIdSuffix = ".study"
            resValue("string", "app_name", "StudyPipe")
            signingConfig = signingConfigs.getByName("debug")
''')
main = java / 'MainActivity.java'
replace(main, '        super.onCreateOptionsMenu(menu);', '''        super.onCreateOptionsMenu(menu);
        menu.add("Study mode").setOnMenuItemClickListener(item -> {
            StudyMode.settings(this);
            return true;
        });''')
replace(main, 'if (!UpdateSettingsFragment.wasUserAskedForConsent(this)', 'if (false && !UpdateSettingsFragment.wasUserAskedForConsent(this)')
replace(main, 'if (sharedPreferences.getBoolean(app.getString(R.string.update_app_key), false)', 'if (false && sharedPreferences.getBoolean(app.getString(R.string.update_app_key), false)')
replace(java / 'fragments/list/BaseListFragment.java', '''    private void onStreamSelected(final StreamInfoItem selectedItem) {
        onItemSelected(selectedItem);''', '''    private void onStreamSelected(final StreamInfoItem selectedItem) {
        if (selectedItem.getServiceId() == org.schabi.newpipe.extractor.ServiceList.YouTube.getServiceId()) {
            org.schabi.newpipe.StudyMode.check(requireActivity(), selectedItem.getName(), () -> {
                if (isResumed()) openStudyStream(selectedItem);
            });
        } else {
            openStudyStream(selectedItem);
        }
    }

    private void openStudyStream(final StreamInfoItem selectedItem) {
        onItemSelected(selectedItem);''')
shutil.copy(Path(__file__).with_name('StudyMode.java'),java)
