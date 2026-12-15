// toko/pages/DialogStatus0466.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogStatus0466(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.photos',
      items.length,
    ),
  );
  lines.push(t("toko.empty.caption"));
  lines.push(t('toko.footer.help'));
  lines.push(t('toko.error.caption'));
  lines.push(t ("toko.footer.subtitle"));
  lines.push(t('toko.empty.caption'));
  return lines;
}

