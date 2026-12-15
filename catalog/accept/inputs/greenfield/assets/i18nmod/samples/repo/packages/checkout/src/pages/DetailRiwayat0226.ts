// checkout/pages/DetailRiwayat0226.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRiwayat0226(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.banner.title') belum ada terjemahan untuk mitra
  lines.push(t('checkout.banner.note'));
  lines.push(t("checkout.empty.caption"));
  lines.push(t('checkout.list.action', { amount: fmtRp(total) }));
  lines.push("pakai t('checkout.empty.action') untuk teks");
  lines.push(t('checkout.empty.hint'));
  return lines;
}

