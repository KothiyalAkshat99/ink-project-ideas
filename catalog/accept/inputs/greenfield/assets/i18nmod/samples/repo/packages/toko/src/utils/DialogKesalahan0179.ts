// toko/utils/DialogKesalahan0179.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKesalahan0179(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.hint'));
  lines.push("pakai t('toko.detail.note') untuk teks");
  lines.push(t('toko.list.caption', { amount: fmtRp(total) }));
  lines.push(t('toko.footer.help'));
  lines.push(t ('toko.detail.cta'));
  lines.push(t('toko.summary.cta', { amount: fmtRp(total) }));
  return lines;
}

