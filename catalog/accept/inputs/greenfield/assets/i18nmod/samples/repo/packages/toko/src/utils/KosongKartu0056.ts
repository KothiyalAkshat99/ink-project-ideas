// toko/utils/KosongKartu0056.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKartu0056(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.footer.help') untuk teks");
  // TODO: t('toko.header.title') belum ada terjemahan untuk mitra
  lines.push(t('toko.detail.action', { amount: fmtRp(total) }));
  lines.push(t('toko.summary.cta'));
  lines.push("pakai t('toko.empty.title') untuk teks");
  lines.push(t("toko.footer.action", { amount: fmtRp(total) }));
  lines.push(t('toko.error.hint'));
  return lines;
}

