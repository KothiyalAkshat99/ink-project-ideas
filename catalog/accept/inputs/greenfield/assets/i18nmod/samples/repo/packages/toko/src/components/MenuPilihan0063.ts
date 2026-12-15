// toko/components/MenuPilihan0063.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuPilihan0063(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.title', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.help'));
  lines.push("pakai t('toko.header.title') untuk teks");
  lines.push(t("toko.footer.title", { amount: fmtRp(total) }));
  lines.push(t('toko.footer.hint'));
  lines.push(t('toko.dialog.help'));
  return lines;
}

