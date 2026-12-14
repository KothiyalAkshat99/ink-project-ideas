// promo/pages/RiwayatKesalahan0361.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKesalahan0361(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.summary.cta') untuk teks");
  lines.push(t("promo.banner.caption"));
  lines.push(t('promo.summary.action'));
  lines.push(t("promo.footer.subtitle", { amount: fmtRp(total) }));
  // TODO: t('promo.header.notice') belum ada terjemahan untuk mitra
  lines.push(t("promo.detail.help"));
  lines.push(t("promo.form.note"));
  return lines;
}

