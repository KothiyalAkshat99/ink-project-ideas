// promo/utils/InfoRiwayat0047.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoRiwayat0047(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.list.hint') untuk teks");
  // TODO: t('promo.header.note') belum ada terjemahan untuk mitra
  lines.push(t('promo.footer.action', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.title'));
  lines.push(t("promo.form.help"));
  return lines;
}

