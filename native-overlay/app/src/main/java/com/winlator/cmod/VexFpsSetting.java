package com.winlator.cmod;

import android.view.View;
import android.widget.ArrayAdapter;
import android.widget.Spinner;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** Bind the saved presentation limit and retain custom values set from the in-game menu. */
public final class VexFpsSetting {
    private VexFpsSetting() {}

    public static Spinner bind(View root, int current) {
        Spinner spinner = root.findViewById(R.id.SVexFps);
        List<Integer> rates = new ArrayList<>(Arrays.asList(0, 30, 60));
        if (!rates.contains(current)) rates.add(current);
        List<String> labels = new ArrayList<>();
        boolean turkish = "tr".equals(java.util.Locale.getDefault().getLanguage());
        for (int rate : rates) labels.add(rate == 0 ? (turkish ? "Sınırsız" : "Unlimited") : rate + " FPS");
        ArrayAdapter<String> adapter = new ArrayAdapter<>(root.getContext(),
                android.R.layout.simple_spinner_dropdown_item, labels);
        spinner.setAdapter(adapter);
        spinner.setTag(rates);
        spinner.setSelection(rates.indexOf(current));
        return spinner;
    }

    public static int selected(Spinner spinner) {
        return (Integer)((List<?>)spinner.getTag()).get(spinner.getSelectedItemPosition());
    }
}
