# Changes

What is new in each version, for people who use Furl. The app shows these lines when it offers an update.

## Not released: what is new on the branch `experimental`

- Smaller archives: Silesia, a well-known mixture of files, takes 6 to 8 % less at all levels, and source code 1 to 3 % less at Balanced and Maximum.
- Programs for ARM64 (phones, newer Macs, Windows on ARM) take 5 to 6 % less, at all levels.
- New: pictures in GIF files are opened as well, from Balanced on. They get a quarter to a third smaller; 7-Zip and zstd get nothing out of them. When you extract them they are the very same files again.
- New: files that stand in others as letters (base64) become files again, from Balanced on: what is attached to e-mails, pictures in web pages and drawings, certificates. If something in there is packed, that is opened as well. A mailbox full of attachments gets 20 to 33 % smaller than before,
  and a third smaller than with 7-Zip at its strongest setting.
- New: tables of numbers are packed column by column, at all levels. Tracks of GPS receivers, lists of prices and catalogues of stars take about half as much as before, other tables up to a third less.
- New, as an experiment: the level Ultra makes files smaller still, source code another 10 to 12 %, large programs 5 to 9 %, books 2 to 4 %, small databases up to a third. It takes longer for that, also to extract: up to five times as long, and more so on processors with few cores. A switch in
  the settings brings it into the app, for `.furl` archives; on the command line it is `-4`.
- New in the command line, as an experiment: `furl m system.furl C: --disk` keeps an image of the whole disk that a drive lies on, with all its partitions as they were at the same moment, and with what a PC needs to start.
  It is extracted as a virtual disk (.vhdx). Nothing is ever written to a real drive. Drives that Windows cannot copy as they are at one moment, such as those with FAT32, are named, also with `-q`; the exit code is 1 then, and `--keep` leaves all
  earlier versions in place, because one of them may be the last good one.
- Linux: the command line tool can be built for ARM64 as well (`./build-linux.sh --arm64`), for servers and small computers with such a processor. Archives are the same as on a PC, and those of all earlier versions can be opened.
- Small folders with text, such as a few files of source code or translations, get up to 6 % smaller from Balanced on, and are packed up to a tenth quicker.
- Less memory: Maximum needs up to a half less to pack. Balanced needs a quarter to a third less to pack folders of small files.
- Time: Maximum packs large mixed files and programs about a tenth quicker, and Balanced single files full of text. Everything else takes about as long as before. Fast takes up to 8 % longer for mixed data, which it makes 6 % smaller.
- Quicker while Windows has hardly any memory free, as on a PC that has been busy for hours: up to a third less time to pack and to unpack, most at the higher levels. Otherwise as quick as before. Furl had asked for memory in a way that only pays while much of it is free.
- Folders with thousands of small files are unpacked up to 12 % quicker.
- Archives have version 5 of the format. Furl 1.5 and older cannot open them; the other way around, all older archives can be opened. An archive that keeps versions gets version 5 as soon as you add something to it.
- Archives with a password: Furl notices if somebody has changed the beginning of the file, which says where everything lies, and refuses the archive. Contents and names were safe before as well. That goes for archives that this version makes or changes.
- Archives that keep versions stand more damage: they have copies of their beginning, without which nobody could open them. So they can still be opened if just that gets damaged.

## 1.5.7

### Important

- Important if you use `--keep`: the last backup of a file could be deleted while the file itself could not be read. That happened in rare cases with links to folders, with a drive that went away while Furl was at work, and with
  two folders of the same name in one backup. Now this backup stays, and so do the earlier versions.
- Important if you keep versions: a new version could have a file as it was before its last change, without a word. That concerns files with a second name (hard link) and files that a program still had open. The next version that
  you make puts it right.
- Important on Linux if several people change the same archive: what one copy of Furl had added could be lost if another one was at work at the same moment, although both said that it was done. That only happened with archives that belong to somebody else. Now the second one says that the archive is open.

### Better

- Furl speaks Simplified Chinese (简体中文). It takes the language of Windows, and the globe in the settings changes it at once. The command line and the right-click menu stay English for now.
- The app starts quicker: its window is there after 90 ms instead of 120 on a fast PC. Making the window larger or smaller takes less work as well.
- A better animation while Furl works: the roll turns evenly instead of in jerks, a finished one is pulled tight, and an unfurled ribbon opens without a jump and swings until it lies still.
- Compact UI is easier to read: text is as large as in the normal look now, and as much fits into a window as before.
- "Replace" while extracting counts for the file that you were asked about. If another one has taken its place by the time Furl gets there, it asks again. "Do the same for the rest" and `-y` replace everything, as before.
- Two folders of the same name in one backup, such as `A\jobs` and `B\jobs`: if a file in one of them cannot be read, its last backup stays beside the file of the other one, with a number in its name.

### Fixed

- What `-x` or `--links-outside skip` leaves out stays out. In rare cases it came back from the version before.
- "Skip" while extracting: Furl wrote its file all the same if the one in the way was gone by the time you answered.
- While Furl asks about links, a file or folder can become a link to another place. Nothing from there gets into the archive any more without a question of its own.
- The first `furl s` into an ordinary archive left out a file that is a second name (hard link) of this archive.
- "Test archive" in the app uses no more processor threads than the settings allow.
- The totals after a job count what was really packed or extracted, so without the files that you skip.
- An archive with versions whose newest state cannot be read, because the power went off while it was written or because the file is damaged: Furl used the state before that. `furl x` and "Extract here" did so without a word, and sometimes even `furl t` said that everything is in order.
  Now Furl says so everywhere, and the command line ends with 1. The next snapshot puts it right, gets a number of its own, and `--keep` deletes nothing that time. The same goes for a single folder out of a damaged TAR, ZIP or 7z file, and `furl l` tells that an archive is damaged.
- ZIP files in parts (`.zip.001`): if only the last part is missing, Furl notices that now. It said that everything is in order when all files happened to lie in the others.
- If the PC is shut down while the app is at work, it clears up first and leaves no unfinished file behind.
- Adding to an archive or deleting from it is safe if the power fails right afterwards: the old archive only goes when the new one is on the disk for sure. Archives with versions always did that.
- 7z and ZIP files from Linux: devices and pipes in there no longer come out as empty files without a word. Furl names them and leaves them out, as it always did for TAR.
- `furl l` and `furl i`: names and comments in an archive can no longer pass for something that Furl says. On Linux a line break in a name looked like another file, and a comment could add a line such as "Encrypted yes".
- Names with hidden marks that turn text around show these marks now. With them, a program could look like a picture.
- To add a folder to an archive that has a file of the same name no longer removes that file. Both are in there now, and one of them gets a number when they are extracted, as it always was the other way round.
- A name that is too long for the disk is called that. Furl said that it "was not found".
- The app: if the disk is full in the middle of extracting, Furl says where that is which there was room for. An update whose download breaks off says so, instead of that the file is not what it should be, and so does a second window that wants to update at the same time.
- Linux: files in `/proc`, `/sys` and the like went into archives as empty files. They have no size and lie on no disk, so Furl names them and leaves them out. A snapshot with `--keep` goes on as before.
- Ctrl+C while Furl asks for a password always ends it. If it came just as the question appeared, Furl went on waiting.
- `furl f`: a range such as `4-99` is refused if there is no version 99, instead of deleting everything from 4 on.
- The app: should Furl come upon a mistake of its own during a job, while it opens an archive or while it looks for updates, it says so now. Its window would have waited for ever.
- The app: files whose names Windows does not take, such as `aux.txt` or `notes.` from an archive that was made elsewhere, can be opened with a double click and dragged out. Until now nothing happened, or they were missing.
- The app: what you change in the settings of one window stays. Until now another window that had been open before brought the old settings back when it was closed, also "Look for updates", and the list of recent archives lost what had been added meanwhile.

## 1.5.6

- Important if you use `-p`: a password for something new in a `.furl` archive that has none did nothing. `furl a` and `furl s` stored it openly and did not say so. Now Furl refuses, and leaves the archive as it is.
  If you have added something with a password to such an archive, make a new one with the password. New archives, those that had a password already, and ZIP and 7z files were never affected.
- `-p ""`, as from a script whose variable is empty, no longer makes an archive that is open to everybody: `a`, `s` and `m` refuse it.
- Versions of a folder: if a file had been renamed or moved and later came back under its old name, for example as a copy, Furl could not add another version from then on. It said that it or the disk had made a
  mistake, and the same happened the next time. Nothing in the archive was lost or damaged. It works now, also in archives that have been made before.
- Right-click menu: the entry "Furl" is there however many files and folders you select. Until now it was gone as soon as there were more than 100.
- New: while Furl works, two meters show how much of the processor and of the memory it uses itself, in the small window as well.
- New: the app asks about links. Those in a folder can lead to something outside of it, which then goes into the archive as well. Now Furl asks before it does that: it shows these links and what they lead to, and you can include
  what is there or leave it out. If there are links to other places again in what you include, it shows you those as well. The command line goes on as before, but says so, and names one of them; `--links-outside skip` leaves them all out and names each, `--links-outside ask` asks. Files in
  the cloud (OneDrive) and on volumes with deduplication are no links and are always packed.
- New: background mode. `Background` stands beside `Pause` while Furl works, in the small window as well: the job goes on, but everything else on the PC gets the processor and the disk first, so that
  nothing stutters. Another click brings back full speed. On the command line it is `--background`, for backups that run on the side.
- When a job is done, Furl shows everything that it knows about it: files and folders, sizes, speed, how much of the processor was in use on average and at most, and the most memory.
- New: "Compact UI" in the settings makes everything smaller, in all windows, so that more fits into them. Text only gets a little smaller, so that it stays easy to read.
- Maximum could not pack a TAR file or the image of a disc in which photos come after a recording that does not say how long it is, as programs write it that record into a pipe. Furl said that it had made a mistake and
  kept no archive. Archives that it did make were never affected.
- Versions of a folder: if a drive or a network folder goes away while Furl is at work, its files no longer count as deleted. The new version keeps their last contents, and `--keep` leaves all earlier versions in place this time.
- Versions of a folder: if several links lead to the same folder, and a file in there is open in another program just when Furl goes there by another link than the last time, the new version keeps its last contents. Until now the file
  was missing from it, and `--keep` could delete the versions that had it.
- An archive never has an older copy of itself in it. Until now that could happen if the archive lies in the folder that is packed, and a link or a second name (hard link) leads to it.
  On some network drives, and probably on memory sticks, it happened without any link as soon as such an archive was made or changed a second time. Extracting an archive there can no longer replace the archive itself either.
- `-x` leaves something out also where a folder is missing at the moment and the new version takes its last contents from the one before.
- Extracting never replaces a file that nobody has been asked about. Until now that happened to one that another program made after Furl had looked and before it wrote its own, also with "Skip" and "Keep both". Now Furl asks about
  such files, or does with them what was said about all others.
- Several copies of Furl can no longer undo each other's work: if two of them added something to the same ordinary archive at the same time, both said that it had worked, but only what the last one had added was in there. Now one of them goes first, and
  the other says that the archive is open. The same goes for two that make an archive of the same name, and for other programs that change it meanwhile. On most disks an archive can also be changed now while another window of Furl has it open.
- While Furl asks about links, somebody can let one of them lead to another place. Nothing from there gets into the archive any more without a question of its own, whatever the answer was.
- Archives that unpack themselves only open a file that they have just unpacked. If another one of the same name, size and time was there already and you chose to skip or to keep both, that one was opened.
- An image of a disk whose table of partitions was damaged in a certain way kept Furl busy for ever.
- Quicker while Windows has hardly any memory free, as on a PC that has been busy for hours: up to a third less time to pack and to unpack, most at Maximum. Otherwise as quick as before. Furl had asked for memory in a way that only pays while much of it is free.
- A theme that you choose in one window is there in all others at once. Until now, a window that had been open before could bring the old one back when it was closed.

## 1.5.5

- Important if you pack folders with links to files in them (symbolic links): in `.furl` archives they came out as empty files, in all versions so far, and Furl did not say so. Now what they lead to
  is packed, as it always was for ZIP and 7z. Archives that have been made before do not have these contents, so pack such folders again. Ordinary files were never affected, nor were
  shortcuts and files in the cloud.
- Links to folders are followed as well; until now they became empty folders. Furl names what it leaves out: links that lead to nothing or to a whole drive, and those that lead back to a folder that
  they lie in, unless that is packed anyway.
- Versions of a folder: if a file or folder cannot be read, the new version keeps its last contents, also behind a link whose drive is missing. Until now a file could be missing from the first
  snapshot of an ordinary archive, and a folder could come back from an older version. When that happens, `--keep` leaves all earlier versions in place this time.
- On Windows, choosing a file by name on the command line could extract, exclude or delete a second file as well, for example both `Maße.txt` and `Maẞe.txt`.
- Extracting a folder where a file of the same name already stands leaves that file's time and attributes alone and reports the conflict.
- Command line: `furl t` now uses the number of threads set with `-t`. `furl x` and `furl d` recognise folders by name even when only the files below them are listed in the archive.

## 1.5.4

- New: a pause. While Furl packs, extracts or tests, `Pause` stands beside `Cancel`, in the small window as well. The disk and the processor are free until you press `Resume`, and the time that is
  left stays right. What Windows has already taken over may still go to the disk for a few seconds.

## 1.5.3

- Archives that keep versions: deleting old versions could fail, also with `--keep`, and in rare cases adding a new one. Furl said that what was written could not be read, or that it had made
  a mistake, and the same happened the next time. Nothing was lost in either case. It works now, also in archives that have been made before.

## 1.5.2

- Files that are replaced stay until the new ones are complete and have been checked. Until now the old one was deleted first: after a damaged archive, a full disk or a click on
  Cancel it was gone. For a moment there has to be room for both.
- Extracting never replaces the archive that is being extracted, if it has something in it with its own name. All other files come out as usual.
- Versions of a folder: if a folder or a drive that you name is not there, the new version keeps what it had the last time, and `--keep` does not delete any versions then. Until now such a
  version was empty, and with `--keep 1` it was the only one left.
- Command line: `furl x` no longer replaces files when nobody can be asked, as in a script or with `-q`. They stay as they are and the exit code is 1; `-y` replaces them. `-v` is only
  taken by commands that read: `d` with an old version deleted from the latest one. `-x` also goes for files that you name yourself.
- Extracting and deleting a folder mean the same files now, also in ZIP files from elsewhere that have both "Docs" and "docs".
- Text fields: the first arrow key moves the caret by one letter, and no longer to the beginning.
- Archives that have been cut into more than 999 parts can be opened, and if a part is missing Furl says which one.
- ZIP files in which some files have another password: those are no longer called damaged.
- Furl takes the libraries of Windows only from Windows' own folder, and cancelling the search for updates is safe.

## 1.5.1

- Important if you use Maximum: Furl 1.5.0 could make an archive that nobody could open again, although it said that all went well. That could happen when the
  same small pictures lay in several places, for example in a folder and in the image of a disc. It does not happen any more, and Furl 1.5.1 opens those archives:
  nothing in them is lost.
- Before Furl says that an archive is done it now reads its table of contents once more, like everybody who opens it. If that ever fails the new archive is not kept,
  and the one that was there before stays as it was.

## 1.5.0

- New: archives that keep versions. Choose "Keep versions" for a new archive, or "Versions" in an open one. Whenever you add the folder again, only what has changed is read and
  stored: a few kilobytes for 50 changed files of 4,500, in less than a second. Look into any version, extract it, or delete those you no longer need, which gives back their
  space. If the PC goes off in the middle, all earlier versions are still there. Command line: `furl s`, `v` and `f`.
- Balanced makes large folders a quarter smaller: many files of a few hundred kilobytes, more than 300 MB in all, like a program with everything that belongs to it or
  what a compiler leaves behind. 6 GB of the latter: 785 MB instead of 1,066, and 947 with 7-Zip at its strongest setting. It takes longer than before, but still
  less than with zstd.
- Balanced is a lot quicker for files that are packed already, packages and Office documents for example: a sixth of the time to pack, a third to extract. It only opens
  what is worth its time now; such archives get larger than with 1.4, but stay smaller than those of 7-Zip. Maximum opens everything, as before.
- Fast makes folders of small files 5 to 12 % smaller, for a little more time.
- Uncompressed sound gets a good deal smaller at every level. Recordings with 16 bits take about a fifth less than with 1.4; those with 24 bits or 32-bit floats, which Furl did
  not recognise before, 30 to 60 % less.
- Photographs get a fifth smaller with Maximum. Furl knows how JPEG works now, and makes the very same files again when you unpack, bit for bit.
- Lists of identifiers and checksums get as small as they should: tables full of GUIDs or hashes came out at their full size with Maximum and hardly smaller with
  Balanced, now at a fifth.
- Maximum takes about a tenth less time for source code and other text, for archives of the same size.
- Extracting much text that was packed with Maximum: from about a gigabyte on 1.3 to 1.8 times as fast on PCs with a graphics card that has memory of its own and a
  driver for Vulkan 1.3. Every block that comes from the card is checked, and without a card everything works as before. `furl --no-card` does without it.
- New: Furl for Linux, the command line tool for x86-64. Unpack `furl-1.5.0-linux-x64.tar.gz` and start `./furl`. Archives are the same as on Windows; the rights of files, symbolic links
  and names that Windows does not take are kept. For kinds other than .furl and .zip it uses the libarchive and 7-Zip of the system.
- New in the command line, and experimental for now: images of drives. `furl m backup.furl D:` keeps a whole drive as another version, without free space, page file and hibernation file, also while it is in
  use. It is extracted as a virtual disk (.vhdx), which Windows opens with a double click. There is no restore that a PC could start from. Files with the contents of a disk (.vhdx, .img) work as well. Drives in use need administrator rights.
- Fixed: an archive could come out damaged if a file in it had been packed in a very unusual way before, with more than 16 MB in a single block. The packers that we
  know do not do that. Since 1.4 Furl opens such files.
- A self-extracting archive that is started with `-y` only unpacks. It no longer opens the file that its maker has suggested, because nobody has been asked.
- Fixed: `furl d` failed if the password had been typed in instead of given with `-p`.
- New archives can only be opened by Furl 1.5 and later; earlier versions say that they were made by a newer one. This version opens all that earlier ones have made.

## 1.4.2

- Fixed: Furl could crash while it extracted large folders, usually after a few seconds. That happened if something in a later part of the archive also
  occurs in a big file (100 MB and more) further in front. Nothing is wrong with such archives: this version extracts them.

## 1.4.1

- "Furl here" in the right-click menu no longer makes self-extracting archives after you have made one in the app. That choice is for one archive only
  and is not remembered; all other kinds still are.

## 1.4.0

- New: files that are packed already get smaller, too. Furl opens what is packed inside of files, compresses the contents in its own way, and makes the very
  same files of them again when you unpack, bit for bit. That goes for ZIP, JAR, APK, NuGet, DOCX and the like, GZIP, PNG pictures, PDF, and for programs and installers
  with such data in them. If the contents also lie beside such a file, it takes next to nothing. The folder of a released program: 40 MB instead of 96, and 93 with 7-Zip
  at its strongest setting.
- Balanced and Maximum do that; they take longer for such files. Fast leaves them as they are. Archives with opened files can only be read by Furl 1.4 and later,
  earlier versions say that they were made by a newer one.
- New: self-extracting archives. Choose `.furl.exe` as the kind of a new archive, and it unpacks itself on any PC with Windows 10 or 11, for people who do not
  have Furl. You can suggest a file that is opened afterwards, a setup.exe for example. It takes 1.6 MB more. Windows usually hides ".exe", so such an
  archive is seen as "name.furl" with Furl's icon.
- They can be protected with a password, opened with Furl and changed like any other archive. For the command line there are `-sfx` and `--open`, and the
  archives themselves understand `-s`, `-y`, `-o` and `-p`.
- Self-extracting archives of 7-Zip and WinRAR also open when their file names are encrypted, and when you drop them on the window.
- Adding files to a self-extracting archive of 7-Zip no longer turns it into something that cannot be started. Furl leaves those as they are now.

## 1.3.1

- The right-click menu has one entry now, "Furl", with all commands in its submenu. Up to now there were as many as five on an archive.

## 1.3.0

- Archives of more than 256 MB get smaller, often by a lot: whatever repeats anywhere in them is stored only once now, however far apart it is. Before,
  Furl only found it nearby. Build folders, backups and several versions of a project gain most. One folder of 7.3 GB got 24 % smaller
  at every level; with Maximum it is 11 % smaller now than with 7-Zip at its strongest setting. Packing it takes less time than before.
- Such archives can only be opened by Furl 1.3 and later; earlier versions say that they were made by a newer one. All others can still be opened by
  every version.
- Sounds in stereo inside of tar files get smaller with Maximum.

## 1.2.0

- Furl is installed for everybody who uses the PC now, in Program Files. That is why Windows asks for administrator rights when it is installed
  or updated. The copy that you have, which was for you alone, moves over by itself, and your settings stay.
- Jobs from the right-click menu have a small window of their own. When all went well it closes after a second; Settings can change that, under
  Explorer.
- New in the right-click menu: "Furl here" packs files and folders at once and asks nothing.
- `.furl` files open with Furl from now on. The installer can also offer Furl for ZIP, 7z, RAR and other archives.
- Cancelling and closing work at once, whatever kind of archive Furl is busy with.
- Old ZIP archives: the app shows names with letters like ä or é correctly now, as the command line did before, and it takes passwords with
  such letters that other programs have set.
- Damaged ZIP archives: every file that cannot be extracted is reported now.
- Furl no longer changes TAR archives with several global headers in a way that makes them unreadable.
- Furl is written in Rust now, no longer in C++. It makes the same archives as before, just as fast.

## 1.1.1

- The installer adds Furl to the right-click menu of files, folders and archives, unless you untick that. An update leaves the menu as it is:
  the switch for it is in Settings, under Explorer.
- An update no longer takes `furl` out of the command line (PATH). If that has happened to you, start the installer once more and tick the box
  for it.

## 1.1.0

- The standard level (Balanced, `-2`) packs large files about twice as quickly and unpacks them a little sooner. For that their archives get
  larger: by 8 % for mixed data and up to 16 % for programs. Most are still smaller than those of 7-Zip at its strongest setting. Who wants
  them as small as before takes Maximum.
- Folders full of small files, such as source code, are packed more thoroughly: they take up to a third longer than before and get up to 3 %
  smaller, most of them smaller than with 7-Zip.
- Maximum (`-3`) takes a fifth to a half less time, for archives of the same size, and a third less memory for large ones.
- Large archives: less time is lost between their parts.
- Archives made by this version can be opened with 1.0 as well, and the other way round.
- `furl --version` and `furl --help` do what everybody expects.

## 1.0.0

- The first release: the `.furl` format, an app and a command line tool for Windows.
- Opens ZIP, 7z, RAR, TAR, ISO, CAB and many other archives; creates and changes ZIP, 7z and TAR.
- Looks for updates and installs them when you want it.
