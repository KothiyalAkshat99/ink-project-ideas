// toko/components/KosongPanel0354.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPanel0354(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.header.caption"));
  lines.push(t('toko.footer.action'));
  lines.push("pakai t('toko.list.title') untuk teks");
  lines.push(t('toko.dialog.caption'));
  lines.push(t("toko.dialog.title", { amount: fmtRp(total) }));
  lines.push(t('toko.error.note'));
  lines.push(t("toko.footer.help"));
  return lines;
}

