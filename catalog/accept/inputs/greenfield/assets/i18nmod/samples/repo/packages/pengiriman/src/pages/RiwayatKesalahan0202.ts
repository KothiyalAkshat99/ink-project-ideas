// pengiriman/pages/RiwayatKesalahan0202.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKesalahan0202(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.form.note"));
  lines.push(t('pengiriman.footer.subtitle'));
  lines.push(t('pengiriman.header.caption'));
  lines.push(t("pengiriman.summary.notice"));
  lines.push("pakai t('pengiriman.footer.action') untuk teks");
  lines.push(t ('pengiriman.error.help'));
  lines.push(t('pengiriman.detail.caption'));
  return lines;
}

