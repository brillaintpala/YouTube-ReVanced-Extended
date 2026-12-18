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

# Use the existing root back-stack entry so Back exits instead of revealing tabs.
replace(java / 'util/NavigationHelper.java', 'new MainFragment()',
        'SearchFragment.getInstance(ServiceHelper.getSelectedServiceId(org.schabi.newpipe.App.getInstance()), "")')
replace(main, 'if (fragment instanceof MainFragment) {', '''if (fragment instanceof MainFragment || (fragment instanceof SearchFragment
                && getSupportFragmentManager().getBackStackEntryCount() <= 1)) {''')
replace(main, 'ITEM_ID_FEED, ORDER, R.string.fragment_feed_title', 'ITEM_ID_FEED, ORDER, "Study mode"')
replace(main, 'NavigationHelper.openFeedFragment(getSupportFragmentManager());', 'StudyMode.settings(this);')
text = main.read_text().replace('ITEM_ID_FEED', 'ITEM_ID_STUDY')
start = text.index('        //Kiosks\n')
end = text.index('        //Settings and About', start)
main.write_text(text[:start] + text[end:])

# Filter before adapter notifications so RecyclerView counts stay consistent.
adapter = java / 'info_list/InfoListAdapter.java'
replace(adapter, '    public void addInfoItemList(@Nullable final List<? extends InfoItem> data) {', '''    public void addInfoItemList(@Nullable final List<? extends InfoItem> incoming) {
        if (incoming == null) return;
        final List<InfoItem> data = new java.util.ArrayList<>(incoming.size());
        for (final InfoItem item : incoming) {
            if (item instanceof StreamInfoItem) {
                final org.schabi.newpipe.extractor.stream.StreamType type =
                        ((StreamInfoItem) item).getStreamType();
                if (type == org.schabi.newpipe.extractor.stream.StreamType.LIVE_STREAM
                        || type == org.schabi.newpipe.extractor.stream.StreamType.AUDIO_LIVE_STREAM) {
                    continue;
                }
            }
            data.add(item);
        }
        if (data.isEmpty()) return;''')
