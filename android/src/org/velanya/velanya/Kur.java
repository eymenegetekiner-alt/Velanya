package org.velanya.velanya;

import android.app.Activity;
import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.Intent;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import java.io.File;
import java.io.FileNotFoundException;

/** Oyunun indirdigi guncelleme.apk dosyasini (yalniz onu) Android'in kurulum ekranina verir. */
public class Kur extends ContentProvider {
    static final String AD = "guncelleme.apk";
    static final String TUR = "application/vnd.android.package-archive";

    public static void ac(Activity a, String yol) {
        Uri u = Uri.parse("content://" + a.getPackageName() + ".kur/" + AD);
        Intent i = new Intent(Intent.ACTION_VIEW);
        i.setDataAndType(u, TUR);
        i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
        a.startActivity(i);
    }

    private File dosya() {
        return new File(getContext().getFilesDir(), AD);
    }

    @Override public boolean onCreate() { return true; }
    @Override public String getType(Uri u) { return TUR; }

    @Override public ParcelFileDescriptor openFile(Uri u, String mode) throws FileNotFoundException {
        if (!("/" + AD).equals(u.getPath()) || !"r".equals(mode)) throw new FileNotFoundException();
        return ParcelFileDescriptor.open(dosya(), ParcelFileDescriptor.MODE_READ_ONLY);
    }

    @Override public Cursor query(Uri u, String[] p, String s, String[] sa, String so) {
        if (p == null) p = new String[] {OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE};
        MatrixCursor c = new MatrixCursor(p, 1);
        Object[] r = new Object[p.length];
        for (int i = 0; i < p.length; i++) {
            if (OpenableColumns.DISPLAY_NAME.equals(p[i])) r[i] = AD;
            else if (OpenableColumns.SIZE.equals(p[i])) r[i] = dosya().length();
        }
        c.addRow(r);
        return c;
    }

    @Override public Uri insert(Uri u, ContentValues v) { return null; }
    @Override public int delete(Uri u, String s, String[] a) { return 0; }
    @Override public int update(Uri u, ContentValues v, String s, String[] a) { return 0; }
}
